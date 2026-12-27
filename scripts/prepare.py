"""Prepare one new v0.1.18 Web source tree. Never edit an existing checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tarfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work"
BUILD = os.environ.get("T3_TW_BUILD", "v0-1-18")
COMMIT = "54edf6af83e72fefa86c2977afdd762b9075101c"
ARCHIVE = WORK / f"t3code-{COMMIT[:8]}.tar.gz"
SHA256 = "915ef52299d9e83727f94eb292eba904a04f285bc705bd23a56189f351f8fdbf"
CONFIG = "apps/web/gt.config.json"
NAMES = "packages/client-runtime/src/locales.ts"
CATALOGS = "apps/web/src/i18n/translations"
LOCALE = "zh-TW"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"重複的識別碼或詞條 {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def _branches(choices):
    if not isinstance(choices, dict) or "other" not in choices:
        raise ValueError("GT 分支缺少 other")
    return tuple((key, _shape(part)) for key, part in sorted(choices.items()))


def _element(node):
    if type(node.get("i")) is not int:
        raise ValueError("無效的 GT 元件編號")
    keys = node.keys()
    if keys == {"i", "v"} and node["v"] in ("v", "n"):
        return "slot", node["i"], node["v"]
    tag = node.get("t")
    if not isinstance(tag, str) or not tag:
        raise ValueError("無效的 GT 元件名稱")
    head = ("element", node["i"], tag)
    if keys == {"t", "i"}:
        return head
    if keys == {"t", "i", "c"}:
        content = node["c"]
        # One upstream code span is a translatable path description.
        if tag == "code" and content not in ("the workspace", "工作區"):
            return head + ("literal", json.dumps(content, sort_keys=True))
        return head + ("content", _shape(content))
    if keys == {"t", "i", "d"}:
        data = node["d"]
        if isinstance(data, dict) and data.keys() == {"t", "b"} and data["t"] in ("p", "s"):
            return head + (data["t"], _branches(data["b"]))
    raise ValueError("不支援的 GT 元件結構")


def _shape(value):
    """Preserve slots inside each branch and element, allowing local word order."""
    if isinstance(value, str):
        return "text", bool(value.strip()), value.count("\n")
    if isinstance(value, dict):
        return _element(value)
    if not isinstance(value, list) or not value:
        raise ValueError("無效的 GT 訊息")
    parts, text = [], []
    for item in value:
        if isinstance(item, str):
            text.append(item)
        elif type(item) is int:
            parts.append(("number", item))
        elif isinstance(item, dict):
            parts.append(_element(item))
        elif isinstance(item, list) and item and isinstance(item[0], str):
            if len(item) == 1:
                parts.append(("variable", item[0]))
            elif len(item) == 3 and item[1] in ("select", "plural", "selectordinal"):
                parts.append(("branch", item[0], item[1], _branches(item[2])))
            else:
                raise ValueError("無效的 GT 分支")
        else:
            raise ValueError("無效的 GT 變數")
    return "sequence", _shape("".join(text)), tuple(sorted(parts, key=repr))


def placeholders(message):
    if not isinstance(message, (str, list)) or isinstance(message, str) and not message.strip():
        raise ValueError("譯文必須是非空文字或 GT 陣列")
    return _shape(message)


def validate(english, translations, glossary):
    if not translations or not glossary:
        raise ValueError("翻譯與詞庫不可為空")
    for key, text in translations.items():
        if key not in english:
            raise ValueError(f"找不到英文識別碼 {key}")
        original = english[key]
        if placeholders(original) != placeholders(text):
            raise ValueError(f"變數不符或 GT 訊息結構改變 {key}")
        if isinstance(original, str) and original in glossary and text != glossary[original]:
            raise ValueError(f"詞庫不符 {key} {original}")


def verify_archive(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError("來源與已驗證的 v0.1.18 壓縮檔不符，已停止")


def prepare(name, *, catalog_text=None):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name):
        raise ValueError("請指定 .work 下的新目錄名稱")
    target = WORK / name
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"拒絕覆寫 {target}")
    verify_archive(ARCHIVE)
    if catalog_text is None:
        catalog_text = (ROOT / "locales/zh-TW.json").read_text(encoding="utf-8")
    translations = json.loads(catalog_text, object_pairs_hook=unique_keys)
    glossary = read_json(ROOT / "glossary/taiwan-terms.json")
    prefix = f"t3code-{COMMIT}/"
    originals = {}

    def select(member, destination):
        if member.name == prefix[:-1]:
            return None
        if not member.name.startswith(prefix):
            raise ValueError(f"非預期來源 {member.name}")
        relative = member.name[len(prefix):]
        if relative in (CONFIG, NAMES):
            originals[relative] = member
            return None
        if relative == f"{CATALOGS}/{LOCALE}.json":
            raise ValueError("上游已提供 zh-TW，請重新確認整合方式")
        return tarfile.data_filter(member.replace(name=relative), destination)

    target.mkdir()
    with tarfile.open(ARCHIVE, "r:gz") as archive:
        archive.extractall(target, filter=select)
        config = json.load(archive.extractfile(originals[CONFIG]))
        names = archive.extractfile(originals[NAMES]).read().decode()
    english = read_json(target / CATALOGS / "en.json")
    validate(english, translations, glossary)
    anchor = '  zh: { native: "中文（简体）", english: "Chinese (Simplified)" },'
    fallback = "  if (exact || TRADITIONAL_CHINESE.test(normalized)) return exact;"
    if names.count(anchor) != 1 or names.count(fallback) != 1 or LOCALE in config["locales"]:
        raise ValueError("上游語系註冊方式已改變")
    config["locales"].append(LOCALE)
    entry = '  "zh-TW": { native: "繁體中文（台灣）", english: "Chinese (Traditional, Taiwan)" },'
    # Windows supplies zh-Hant-TW. Use the upstream normalized base tag so the
    # alias respects language priority, extensions and other Traditional regions.
    alias = '  if (!exact && base === "zh-hant-tw" && supported.includes("zh-TW")) return "zh-TW";'
    names = names.replace(anchor, anchor + "\n" + entry).replace(fallback, alias + "\n" + fallback)
    for path, contents in (
        (CONFIG, json.dumps(config, ensure_ascii=False, indent=2) + "\n"),
        (NAMES, names),
        (f"{CATALOGS}/{LOCALE}.json", catalog_text),
    ):
        with (target / path).open("x", encoding="utf-8") as output:
            output.write(contents)
    web = target / "apps/web"
    for src, dest in [
        (ROOT / "scripts/scoped.config.ts", web / "scoped.config.ts"),
        (ROOT / "tests/zh-TW.browser.test.tsx", web / "src/components/zh-TW.browser.test.tsx"),
    ]:
        with src.open("rb") as source, dest.open("xb") as output:
            shutil.copyfileobj(source, output)
    print(f"v0.1.18 {LOCALE} {len(translations)}/{len(english)} | {len(glossary)} 詞條 | {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        parser.parse_args()
        prepare(BUILD)
    except (OSError, ValueError, tarfile.TarError) as error:
        parser.error(str(error))
