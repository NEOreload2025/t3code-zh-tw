"""Smoke-check the generated Vite bundle without starting a desktop app."""
import argparse
import json
import os
from pathlib import Path

if __package__:
    from .prepare import BUILD, CATALOGS, ROOT, WORK, read_json
else:
    from prepare import BUILD, CATALOGS, ROOT, WORK, read_json


def check(build, expected=None):
    web = build / "apps/web"
    dist = web / "dist"
    manifest = read_json(dist / ".vite/manifest.json")
    page = (dist / "index.html").read_text(encoding="utf-8")
    entry = manifest["index.html"]["file"]
    if f'/{entry}' not in page or not (dist / entry).is_file():
        raise ValueError("找不到 Web 入口")
    if "0.1.18" not in (dist / entry).read_text(encoding="utf-8"):
        raise ValueError("Web 入口缺少預期的 0.1.18 版本")
    source = Path(CATALOGS).relative_to("apps/web")
    chunks = []
    for locale in ("zh", "zh-TW"):
        key = f"{source}/{locale}.json"
        chunk = manifest[key]["file"]
        if not (dist / chunk).is_file() or not manifest[key].get("isDynamicEntry"):
            raise ValueError(f"缺少動態語系資源 {locale}")
        chunks.append(chunk)
    if chunks[0] == chunks[1]:
        raise ValueError("簡中與繁中指向同一資源")
    if expected is None:
        expected = read_json(ROOT / "locales/zh-TW.json")
    if read_json(web / source / "zh-TW.json") != expected:
        raise ValueError("副本的繁中翻譯與專案不符")
    print(json.dumps({"entry": entry, "locales": chunks, "keys": len(expected)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase1", action="store_true", help="驗證原有 694 筆建置")
    args = parser.parse_args()
    build = WORK / BUILD
    baseline = read_json(ROOT / "locales/phase1/zh-TW.json")
    original = args.phase1 or (
        "T3_TW_BUILD" not in os.environ
        and read_json(build / CATALOGS / "zh-TW.json") == baseline
    )
    print(f"檢查 {'Phase 1' if original else '完整翻譯'} 副本　{build}")
    check(build, baseline if original else None)
