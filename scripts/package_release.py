"""Package an already built frontend for manual release review."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from . import prepare, releases


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package(dist, output):
    if dist.is_symlink() or not dist.is_dir() or not (dist / "index.html").is_file():
        raise ValueError("Invalid frontend directory")
    manifest = dist / ".vite/manifest.json"
    if not manifest.is_file() or not (dist / "third-party-licenses.json").is_file():
        raise ValueError("Missing build manifest or third-party license notices")
    if output.exists():
        raise FileExistsError(output)
    members = []
    for path in sorted(dist.rglob("*")):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"Unsupported frontend entry: {path}")
        if path.is_file():
            members.append(path)
    metadata = {
        "upstream_version": releases.BASE,
        "upstream_commit": prepare.COMMIT,
        "catalog_sha256": sha256(prepare.ROOT / "locales/zh-TW.json"),
        "source_archive_sha256": prepare.SHA256,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream, zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in members:
            archive.write(path, "frontend/" + path.relative_to(dist).as_posix())
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            archive.write(prepare.ROOT / name, name)
        archive.writestr("build-info.json", json.dumps(metadata, indent=2) + "\n")
    return sha256(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(f"{package(args.dist, args.output)}  {args.output.name}")
