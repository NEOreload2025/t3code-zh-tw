"""Taiwan Web catalog and isolated frontend. Run as python3 -B -m scripts.zh_tw."""
import argparse
from http.client import HTTPException
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

from . import prepare
from .releases import BASE, EN, INTEGRATION, RELEASES, read_source, version

PACK = prepare.ROOT / "locales/zh-TW.json"
TERMS = prepare.ROOT / "glossary/taiwan-terms.json"


def reject_nonfinite(value):
    raise ValueError(f"JSON 不允許 {value}")


def catalog(text):
    data = json.loads(text, object_pairs_hook=prepare.unique_keys, parse_constant=reject_nonfinite)
    if not isinstance(data, dict) or not data:
        raise ValueError("語系檔必須是非空的 JSON 物件")
    for key, value in data.items():
        if not re.fullmatch("[0-9a-f]{16}", key):
            raise ValueError(f"無效的 GT 識別碼 {key!r}")
        if not isinstance(value, (str, list)) or not value:
            raise ValueError(f"{key} 的訊息須為非空文字或 GT 陣列")
    return data


def english(source, fetch):
    if source.endswith(".json"):
        return catalog(Path(source).read_text(encoding="utf-8"))
    return catalog(read_source(version(source), EN, fetch))


def differences(old, new):
    added = new.keys() - old.keys()
    removed = old.keys() - new.keys()
    changed = {k for k in old.keys() & new.keys() if old[k] != new[k]}
    return added, removed, changed


def show_entries(marker, keys, messages):
    for key in sorted(keys):
        print(marker, key, json.dumps(messages[key], ensure_ascii=False))


def diff(args):
    old = english(args.old, args.fetch)
    new = english(args.new, args.fetch)
    added, removed, changed = differences(old, new)
    print(f"{args.old} → {args.new}　{len(old)} → {len(new)} 筆")
    print(f"新增 {len(added)}　移除 {len(removed)}　同 ID 變動 {len(changed)}　"
          f"不變 {len(old) - len(removed) - len(changed)}")
    if args.details:
        show_entries("+", added, new)
        show_entries("-", removed, old)
        for key in sorted(changed):
            show_entries("<", [key], old)
            show_entries(">", [key], new)
    return 0


def pack_errors(base, translations, glossary):
    if not isinstance(glossary, dict) or not glossary or not all(
        term.strip() and isinstance(text, str) and text.strip() for term, text in glossary.items()
    ):
        raise ValueError("詞庫必須包含非空的原文與譯文")
    for key, translation in translations.items():
        try:
            prepare.validate(base, {key: translation}, glossary)
        except ValueError as exc:
            yield f"{key} {exc}" if key not in str(exc) else str(exc)


def check(args, tag, base, translations):
    target = base if tag == BASE else english(tag, args.fetch)
    different = []
    for path in INTEGRATION:
        reference = read_source(BASE, path, args.fetch)
        if tag != BASE and read_source(tag, path, args.fetch) != reference:
            different.append(path)
    _, absent, changed = differences(base, target)
    dropped = translations.keys() & absent
    review = translations.keys() & changed
    reusable = len(translations) - len(dropped) - len(review)
    print(f"{tag} @ {RELEASES[tag]['commit'][:12]}　Web 英文 {len(target)} 筆")
    print(f"譯文可沿用 {reusable}/{len(translations)}　目標缺少 {len(dropped)}　"
          f"同 ID 需重譯 {len(review)}　目標待譯 {len(target) - reusable}")
    if args.details:
        show_entries("-", dropped, base)
        show_entries(">", review, target)
    for path in different:
        print(f"與 {BASE} 不同　{path}")
    if tag != BASE or different or dropped or review:
        print(f"需人工確認。僅 {BASE} 有對應的建置流程，請勿跨版套用。")
        return 1
    print("符合前端的來源基準。未檢查執行中的桌面程式。")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="T3 Code 台灣繁中套件的離線檢查工具")
    commands = parser.add_subparsers(dest="command", required=True)
    match = commands.add_parser("check", help="核對指定正式版的翻譯與前端整合檔案")
    match.add_argument("version", help="要檢查的版本，例如 v0.1.18")
    compare = commands.add_parser("diff", help="比對兩個版本或兩份英文 JSON 檔")
    compare.add_argument("old", help="舊版標籤或 en.json 路徑")
    compare.add_argument("new", help="新版標籤或 en.json 路徑")
    validate = commands.add_parser("validate", help=f"依 {BASE} 驗證翻譯、詞庫及變數")
    validate.add_argument("--catalog", type=Path, default=PACK, help="待驗證的 GT 翻譯檔")
    apply = commands.add_parser("apply", help="離線建置、驗證並備份切換專案的 Web 前端")
    apply.add_argument("version", help=f"已支援的版本 {BASE}")
    apply.set_defaults(fetch=False, details=False)
    commands.add_parser("restore", help="還原專案內上一個前端，保留切換前的版本")
    for command in (match, compare, validate):
        command.add_argument("--fetch", action="store_true", help="從 GitHub 補齊缺少的已知來源")
        command.add_argument("--details", action="store_true", help="逐項列出異動或待譯原文")
    args = parser.parse_args(argv)
    try:
        if args.command == "restore":
            from . import frontend
            frontend.restore(prepare.WORK)
            return 0
        if args.command == "diff":
            return diff(args)
        tag = version(args.version) if args.command in ("check", "apply") else BASE
        base = english(BASE, args.fetch)
        path = args.catalog if args.command == "validate" else PACK
        catalog_text = path.read_text(encoding="utf-8")
        translations = catalog(catalog_text)
        glossary = prepare.read_json(TERMS)
        errors = list(pack_errors(base, translations, glossary))
        if errors:
            print(f"譯文驗證失敗，共 {len(errors)} 筆", *errors, sep="\n", file=sys.stderr)
            return 1
        missing = base.keys() - translations.keys()
        if args.command in ("check", "apply"):
            result = check(args, tag, base, translations)
            if result or args.command == "check":
                return result
            if missing:
                print(f"正式套用缺少 {len(missing)} 筆翻譯，已停止", file=sys.stderr)
                return 1
            from . import frontend
            frontend.apply(catalog_text)
            return 0
        print(f"{BASE} 驗證通過　翻譯 {len(translations)}/{len(base)}　"
              f"詞庫 {len(glossary)}　英文回退 {len(missing)}")
        if args.details:
            show_entries("?", missing, base)
        return 0
    except (ValueError, OSError, HTTPException, tarfile.TarError,
            subprocess.CalledProcessError, KeyError, RecursionError) as exc:
        print(f"無法完成 {args.command}：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
