"""Read only the Web i18n and desktop menu files pinned for Phase 2A."""
import hashlib
from urllib.request import urlopen

from .prepare import CATALOGS, COMMIT, CONFIG, NAMES, WORK

BASE = "v0.1.18"
EN = f"{CATALOGS}/en.json"
LOCALES = "apps/web/src/i18n/locales.ts"
LOADER = "apps/web/src/i18n/initializeI18n.ts"
MENU = "apps/desktop/src/window/DesktopApplicationMenu.ts"
INTEGRATION = (CONFIG, LOCALES, LOADER, NAMES, MENU)

# GitHub Git blob IDs for the exact bytes at each release commit.
RELEASES = {
    "v0.1.16": {
        "commit": "64fe9a63cd58b36bf61ef950796c1a2f7fcfcbff",
        EN: "868b828c4fc5a0ed35b1e8ee8ca958750b83e807",
        CONFIG: "f9edfd4602aef5a63b9a1223733b4c277b549324",
        LOCALES: "ef635c7b69b9a66fbc51ee29464a016a567b579b",
        LOADER: "51ba395fcd8d36a70c026e84efd378385cbcbe43",
        NAMES: "492a3406347807473411aa6d4a4ff0ba538338e3",
        MENU: "272211a026ef7e134f9d6aba36f09e918aaf8ec7",
    },
    "v0.1.17": {
        "commit": "7d83e0cad934e53da313b1e4e410695d9706669d",
        EN: "a89059b1c67683fcbf90298d259aba4b510012f6",
        CONFIG: "f6c9ca78dff88529ce00666ad70a989b077050af",
        LOCALES: "ef635c7b69b9a66fbc51ee29464a016a567b579b",
        LOADER: "e8330105da0c9b76a10c3b8bcb2f4fcd0d83c7aa",
        NAMES: "492a3406347807473411aa6d4a4ff0ba538338e3",
        MENU: "aa8f7cceddd3b629104892f70dc43405c251f807",
    },
    "v0.1.18": {
        "commit": COMMIT,
        EN: "d25251dd9c7fd16e8640a5b1e9559277ee46396e",
        CONFIG: "f6c9ca78dff88529ce00666ad70a989b077050af",
        LOCALES: "ef635c7b69b9a66fbc51ee29464a016a567b579b",
        LOADER: "e8330105da0c9b76a10c3b8bcb2f4fcd0d83c7aa",
        NAMES: "3d4b4fdbb025d54b14491596b3e25482831e115f",
        MENU: "9552fae09613f10d75ed3c3edf76d10dbf1538ef",
    },
}


def version(value):
    tag = value if value.startswith("v") else "v" + value
    if tag not in RELEASES:
        raise ValueError(f"未驗證版本 {value}，停止相容性判定。已收錄 {', '.join(RELEASES)}")
    return tag


def verify(data, tag, path):
    oid = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    if oid != RELEASES[tag][path]:
        raise ValueError(f"{tag} 的 {path} 與官方 Git blob 不符，未覆寫原檔")


def read_source(tag, path, fetch=False):
    """Never repair a modified cache or use the translated working copy."""
    ref = RELEASES[tag]
    expected = ref[path]
    cache = WORK / "phase2a" / tag / path
    upstream = WORK / "upstream" / path
    # Reuse the Phase 1 original even for an older tag if the blob is identical.
    if cache.exists():
        data = cache.read_bytes()
    elif expected == RELEASES[BASE][path] and upstream.is_file():
        data = upstream.read_bytes()
    elif fetch:
        url = f"https://raw.githubusercontent.com/pingdotgg/t3code/{ref['commit']}/{path}"
        with urlopen(url, timeout=25) as response:
            data = response.read(2_000_000)
        verify(data, tag, path)
        cache.parent.mkdir(parents=True, exist_ok=True)
        with cache.open("xb") as output:
            output.write(data)
    else:
        raise FileNotFoundError(f"缺少 {tag} 的 {path}，可加 --fetch 下載已知版本的官方檔案")
    verify(data, tag, path)
    return data.decode("utf-8")
