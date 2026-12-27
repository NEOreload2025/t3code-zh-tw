import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import releases, zh_tw


def cli(*arguments):
    output = io.StringIO()
    with redirect_stdout(output), redirect_stderr(output):
        code = zh_tw.main(arguments)
    return code, output.getvalue()


class ReleaseTests(unittest.TestCase):
    def test_official_targets_offline(self):
        with patch.object(releases, "urlopen", side_effect=AssertionError("unexpected network")):
            for tag, reuse, expected in [
                ("v0.1.16", 10894, 1),
                ("0.1.17", 11114, 1),
                ("v0.1.18", 11905, 0),
            ]:
                with self.subTest(tag=tag):
                    code, output = cli("check", tag, "--details")
                    self.assertEqual(code, expected, output)
                    self.assertIn(f"可沿用 {reuse}/11905", output)
                    self.assertEqual(output.count("\n- "), 11905 - reuse)
                    if expected:
                        self.assertIn(releases.NAMES, output)
                        self.assertIn("需人工確認", output)
                    else:
                        self.assertIn("符合前端的來源基準", output)

    def test_official_differences(self):
        for older, newer, counts in [
            ("v0.1.16", "v0.1.17", (228, 36, 0, 11209)),
            ("v0.1.17", "v0.1.18", (791, 323, 0, 11114)),
            ("v0.1.18", "v0.1.18", (0, 0, 0, 11905)),
        ]:
            with self.subTest(older=older, newer=newer):
                code, output = cli("diff", older, newer, "--details")
                self.assertEqual(code, 0, output[:200])
                self.assertIn(f"新增 {counts[0]}　移除 {counts[1]}", output)
                self.assertIn(f"同 ID 變動 {counts[2]}", output)
                self.assertIn(f"不變 {counts[3]}", output)
                self.assertEqual(output.count("\n+ "), counts[0])
                self.assertEqual(output.count("\n- "), counts[1])

    def test_unrecognized_version_cannot_fetch(self):
        with patch.object(releases, "urlopen") as request:
            code, output = cli("check", "v99.0.0", "--fetch")
            self.assertEqual(code, 2)
            self.assertIn("未驗證版本", output)
            request.assert_not_called()

    def test_missing_corrupt_and_unverified_download(self):
        tag, path = releases.BASE, releases.MENU
        original = releases.read_source(tag, path).encode()
        with TemporaryDirectory() as folder, patch.object(releases, "WORK", Path(folder)):
            cache = Path(folder) / "phase2a" / tag / path
            with self.assertRaises(FileNotFoundError):
                releases.read_source(tag, path)
            with patch.object(releases, "urlopen", return_value=io.BytesIO(b"wrong")):
                with self.assertRaisesRegex(ValueError, "Git blob"):
                    releases.read_source(tag, path, fetch=True)
                self.assertFalse(cache.exists())
            with patch.object(releases, "urlopen", return_value=io.BytesIO(original)) as request:
                releases.read_source(tag, path, fetch=True)
                self.assertIn(releases.COMMIT, request.call_args.args[0])
                self.assertEqual(cache.read_bytes(), original)
                cache.write_bytes(b"modified")
                with self.assertRaisesRegex(ValueError, "Git blob"):
                    releases.read_source(tag, path, fetch=True)
                self.assertEqual(cache.read_bytes(), b"modified")
                self.assertEqual(request.call_count, 1)


class CatalogTests(unittest.TestCase):
    def test_local_diff_detects_changed_variables_and_text(self):
        with TemporaryDirectory() as folder:
            left, right = (Path(folder) / name for name in ("old.json", "new.json"))
            a, b, c = "a" * 16, "b" * 16, "c" * 16
            left.write_text(json.dumps({a: "Save", b: ["Hi ", ["name"]], c: "Keep"}))
            right.write_text(json.dumps({c: "Keep", b: ["Hi ", ["user"]], a: "Save as"}))
            code, output = cli("diff", str(left), str(right), "--details")
            self.assertEqual(code, 0, output)
            self.assertIn("同 ID 變動 2", output)
            self.assertIn(f'< {a} "Save"\n> {a} "Save as"', output)
            self.assertIn(f'> {b} ["Hi ", ["user"]]', output)
            self.assertNotIn(c, output)

    def test_valid_partial_pack_and_english_fallback(self):
        code, output = cli("validate", "--catalog", str(zh_tw.PACK.parent / "phase1/zh-TW.json"))
        self.assertEqual(code, 0, output)
        self.assertIn("694/11905", output)
        self.assertIn("英文回退 11211", output)

    def test_invalid_pack_reports_all_bad_ids(self):
        with TemporaryDirectory() as folder:
            pack = Path(folder) / "bad.json"
            broken = {
                "4289aa2fe13992f5": "语言",
                "921adb918d97c345": ["重設", ["other"]],
                "ffffffffffffffff": "未知",
                "62510e88066336b3": " ",
            }
            pack.write_text(json.dumps(broken))
            code, output = cli("validate", "--catalog", str(pack))
            self.assertEqual(code, 1, output)
            for key in broken:
                self.assertIn(key, output)
            self.assertIn("詞庫不符", output)
            self.assertIn("變數不符", output)

    def test_invalid_json_never_becomes_a_diff(self):
        for text in ('{}', '[]', '{"bad":"test"}', '{"a":', '{"abc":"x","abc":"y"}',
                     '{"aaaaaaaaaaaaaaaa": null}', '{"aaaaaaaaaaaaaaaa": [NaN]}'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                zh_tw.catalog(text)


if __name__ == "__main__":
    unittest.main()
