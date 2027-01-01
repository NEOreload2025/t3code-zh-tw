import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.package_release import package


class PackageTests(unittest.TestCase):
    def test_archive_contains_frontend_licenses_and_provenance(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dist = root / "dist"
            (dist / ".vite").mkdir(parents=True)
            (dist / "index.html").write_text("entry")
            (dist / ".vite" / "manifest.json").write_text("{}")
            (dist / "third-party-licenses.json").write_text("[]")
            archive = root / "release.zip"
            self.assertEqual(len(package(dist, archive)), 64)
            with zipfile.ZipFile(archive) as result:
                self.assertIsNone(result.testzip())
                self.assertTrue({"frontend/index.html", "frontend/.vite/manifest.json",
                                 "frontend/third-party-licenses.json", "LICENSE",
                                 "THIRD_PARTY_NOTICES.md", "build-info.json"} <= set(result.namelist()))
            with self.assertRaises(FileExistsError):
                package(dist, archive)

    def test_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dist = root / "dist"
            (dist / ".vite").mkdir(parents=True)
            (dist / "index.html").write_text("entry")
            (dist / ".vite" / "manifest.json").write_text("{}")
            (dist / "third-party-licenses.json").write_text("[]")
            (dist / "link").symlink_to(dist / "index.html")
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                package(dist, root / "release.zip")


if __name__ == "__main__":
    unittest.main()
