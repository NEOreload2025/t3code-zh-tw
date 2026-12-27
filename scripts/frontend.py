"""Build in a fresh WSL tree. Only the project-owned Web folder is switched."""
from contextlib import contextmanager, suppress
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4

from . import check_build, prepare
from .releases import BASE

MARKER = ".t3code-zh-tw.json"
HASH = re.compile("[0-9a-f]{64}")


def _directory(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"不是安全的本機目錄 {path}")


def _try_report(message, stream):
    """A diagnostic must never hide the outcome of the atomic rename."""
    try:
        print(message, file=stream, flush=True)
    except (OSError, ValueError) as exc:
        # A failed flush can be retried during Python shutdown, changing exit
        # status to 120. Redirect only a failed original CLI descriptor.
        if isinstance(exc, OSError) and (stream is sys.__stdout__ or stream is sys.__stderr__):
            with suppress(OSError, ValueError), open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), stream.fileno())
        return exc
    return None


def _warn(message, fallback):
    warning = f"警告：{message}"
    try:
        warning.encode(getattr(sys.stderr, "encoding", None) or "utf-8")
    except UnicodeEncodeError:
        warning = f"WARNING: {fallback}"
    _try_report(warning, sys.stderr)


@contextmanager
def locked(work):
    _directory(work)
    root = work / "phase2b"
    root.mkdir(exist_ok=True)
    _directory(root)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("另一個套用或還原作業正在執行") from exc
        yield root
    finally:
        try:
            os.close(fd)
        except OSError as exc:
            _warn(f"關閉前端目錄鎖時發生錯誤：{exc}", "Could not close the frontend lock.")


def digest(folder, *, normalize_manifest=False):
    """Hash relative paths as well as bytes. Do not follow links in a build."""
    _directory(folder)
    if not (folder / "index.html").is_file():
        raise ValueError(f"缺少前端入口 {folder}")
    tree = hashlib.sha256()
    for directory, dirs, files in folder.walk(on_error=_raise):
        dirs.sort()
        for name in sorted(dirs + files):
            path = directory / name
            if path.is_symlink() or not (path.is_dir() or path.is_file()):
                raise ValueError(f"前端含連結或特殊檔案 {path}")
            if path == folder / MARKER:
                continue
            tree.update(os.fsencode(path.relative_to(folder)) + b"\0")
            if normalize_manifest and path == folder / ".vite/manifest.json" and path.is_file():
                # Parallel Vite workers can emit identical manifest entries in
                # different order. Only use this comparison for a repeated apply.
                manifest = json.dumps(prepare.read_json(path), sort_keys=True)
                tree.update(b"F" + hashlib.sha256(manifest.encode()).digest())
            elif path.is_file():
                with path.open("rb") as source:
                    tree.update(b"F" + hashlib.file_digest(source, "sha256").digest())
            else:
                tree.update(b"D")
    return tree.hexdigest()


def _raise(exc):
    raise exc


def current_state(root):
    active = root / "current"
    if not active.exists() and not active.is_symlink():
        return None
    _directory(active)
    marker = active / MARKER
    if marker.is_symlink() or not marker.is_file():
        raise ValueError("拒絕覆寫未受管理的前端目錄")
    state = prepare.read_json(marker)
    if (not isinstance(state, dict) or state.keys() != {"version", "digest", "previous"}
            or state["version"] != BASE
            or state["previous"] is not None and not (
                isinstance(state["previous"], str) and HASH.fullmatch(state["previous"]))):
        raise ValueError("前端備份資訊格式錯誤")
    if state["digest"] != digest(active):
        raise ValueError("現有前端內容已變更，停止切換")
    return state


def _switch(staged, active, replace):
    # WSL2/Linux: one rename, even for two nonempty directories. No delete-first fallback.
    libc = ctypes.CDLL(None, use_errno=True)
    if not hasattr(libc, "renameat2"):
        raise OSError("此環境缺少 renameat2，無法安全切換前端")
    rename = libc.renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    at_fdcwd, no_replace, exchange = -100, 1, 2
    if rename(at_fdcwd, os.fsencode(staged), at_fdcwd, os.fsencode(active),
              exchange if replace else no_replace):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))


def _copy(source, target, expected):
    def exclude(folder, names):
        return [MARKER] if Path(folder) == source else []
    shutil.copytree(source, target, symlinks=True, ignore=exclude)
    if digest(target) != expected:
        raise ValueError("複製期間前端內容改變")


def activate(root, source, *, expected=None):
    """Keep a content-addressed backup before changing the stable directory."""
    active = root / "current"
    state = current_state(root)
    previous = state["digest"] if state else None
    _directory(source)
    if (source / MARKER).exists() or (source / MARKER).is_symlink():
        raise ValueError("候選前端或備份含保留檔名")
    new = digest(source)
    if expected is not None and new != expected:
        raise ValueError("備份內容不符，停止還原")
    if new == previous or (
        expected is None and state
        and digest(active, normalize_manifest=True) == digest(source, normalize_manifest=True)
    ):
        print(f"前端內容相同，保留現有備份　{active}")
        return
    staging = tempfile.TemporaryDirectory(dir=root, prefix="stage-")
    try:
        stage = Path(staging.name)
        if previous:
            backup = root / previous
            if not backup.exists() and not backup.is_symlink():
                _copy(active, stage / "backup", previous)
                _switch(stage / "backup", backup, False)
            if digest(backup) != previous or (backup / MARKER).exists():
                raise ValueError("既有備份已變動，拒絕覆寫")
        target = stage / "new"
        _copy(source, target, new)
        marker = {"version": BASE, "digest": new, "previous": previous}
        with (target / MARKER).open("x", encoding="utf-8") as f:
            json.dump(marker, f)
        if current_state(root) != state:
            raise ValueError("前端在準備期間已變更")
        _switch(target, active, state is not None)
    finally:
        # Cleanup is independent of whether the switch committed. Keep the
        # original exception on failure, and never invite a second restore.
        try:
            staging.cleanup()
        except (OSError, UnicodeError) as exc:
            _warn(f"無法清理暫存目錄 {staging.name}：{exc}", "Could not clean up staging files.")
    message = f"{BASE} 前端目錄　{active}\nSHA-256　{new}\n前一版　{previous or '無'}"
    error = _try_report(message, sys.stdout)
    if error is not None:
        _warn(f"前端已切換至 {new}，無法輸出完整結果。請勿重試還原。{error}",
              f"Frontend switched to {new}. Output failed. Do not retry restore.")


def restore(work):
    with locked(work) as root:
        state = current_state(root)
        if not state or not state["previous"]:
            raise ValueError("沒有可還原的前一版前端")
        backup = state["previous"]
        activate(root, root / backup, expected=backup)


def build(catalog_text):
    name = "web-" + uuid4().hex[:12]
    tree = prepare.WORK / name
    web = tree / "apps/web"
    tools = prepare.WORK / "toolchain/node_modules/.bin"
    # The npm pnpm shim has no shebang. Use its pinned Linux binary directly
    # so exec cannot skip the shim and pick another pnpm from the user's PATH.
    pnpm = tools.parent / "@pnpm/exe.linux-x64/pnpm"
    node = tools / "node"
    for tool in (node, pnpm):
        if not tool.is_file():
            raise FileNotFoundError(f"缺少專案工具 {tool}")
    env = {k: v for k, v in os.environ.items() if not k.startswith("VITE_")}
    env.update(
        PATH=f"{tools}:{env['PATH']}", T3_TW_BUILD=name, APP_VERSION=BASE[1:], CI="1",
        XDG_CACHE_HOME=str(prepare.WORK / "cache"), XDG_DATA_HOME=str(prepare.WORK / "data"),
        PLAYWRIGHT_BROWSERS_PATH=str(prepare.WORK / "browsers"),
        RAYON_NUM_THREADS="2", UV_THREADPOOL_SIZE="2", T3CODE_WEB_SOURCEMAP="0",
        NODE_OPTIONS="--max-old-space-size=4096", MALLOC_ARENA_MAX="2",
    )
    prepare.prepare(name, catalog_text=catalog_text)
    subprocess.run([
        str(pnpm), "--filter", "@t3tools/monorepo", "--filter", "@t3tools/web...",
        "--filter", "@t3tools/desktop", "--filter", "@t3tools/server", "install",
        "--offline", "--frozen-lockfile", "--ignore-scripts", "--store-dir", "../store",
        "--reporter=append-only",
    ], cwd=tree, env=env, check=True)
    subprocess.run(["node_modules/.bin/vp", "build", "--config", "scoped.config.ts"],
                   cwd=web, env=env, check=True)
    check_build.check(tree, json.loads(catalog_text))
    subprocess.run([str(node), "tests/bundle.mjs"], cwd=prepare.ROOT, env=env, check=True)
    return web / "dist"


def apply(catalog_text):
    with locked(prepare.WORK) as root:
        state = current_state(root)
        dist = build(catalog_text)
        if current_state(root) != state:
            raise ValueError("建置期間現有前端已變動，停止套用")
        activate(root, dist)
