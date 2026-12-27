"""Run all destructive/error-path simulations inside fresh temporary directories."""
import io
import json
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import frontend as f, prepare, zh_tw as cli


class CatalogTests(unittest.TestCase):
    def test_complete_reviewed_catalog_without_overlaps(self):
        base = cli.english(cli.BASE, False)
        folder = cli.PACK.parent
        paths = [folder / "phase1/zh-TW.json", folder / "zh-TW.pilot-200.json"]
        paths += [folder / f"reviewed/{cli.BASE}/zh-TW.{g}.json" for g in "ABCDEF"]
        all_entries = {}
        for path in paths:
            part = cli.catalog(path.read_text())
            self.assertFalse(all_entries.keys() & part.keys(), path)
            all_entries.update(part)
        self.assertEqual(base.keys(), all_entries.keys())
        self.assertEqual(all_entries, cli.catalog(cli.PACK.read_text()))
        self.assertEqual(list(cli.pack_errors(base, all_entries, prepare.read_json(cli.TERMS))), [])

    def test_wrong_version_and_partial_pack_never_build(self):
        with patch.object(f, "apply") as apply, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["apply", "v9.9.9"]), 2)
            for tag in ("v0.1.16", "v0.1.17"):
                self.assertEqual(cli.main(["apply", tag]), 1)
            with patch.object(cli, "PACK", cli.PACK.parent / "phase1/zh-TW.json"):
                self.assertEqual(cli.main(["apply", cli.BASE]), 1)
            apply.assert_not_called()


class FrontendTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(TemporaryDirectory()))
        self.root = self.work / "phase2b"
        self.root.mkdir()
        self.active = self.root / "current"
        self.a, self.b = self.work / "A", self.work / "B"
        for d in (self.a, self.b):
            (d / "assets").mkdir(parents=True)
            (d / "index.html").write_text("index")
            (d / "assets/chunk.js").write_text(d.name)
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(redirect_stderr(io.StringIO()))
        self.enterContext(patch.object(prepare, "WORK", self.work))

    def state(self):
        return f.current_state(self.root)

    def test_apply_restore_and_repeat(self):
        self.assertEqual(cli.main(["restore"]), 2)
        with patch.object(f, "build", side_effect=[self.a, self.b, self.b]):
            self.assertEqual(cli.main(["apply", cli.BASE]), 0)
            self.assertEqual(cli.main(["restore"]), 2)
            self.assertEqual(cli.main(["apply", "0.1.18"]), 0)
            expected = self.state()
            self.assertEqual(expected["digest"], f.digest(self.b))
            self.assertEqual(expected["previous"], f.digest(self.a))
            self.assertEqual(cli.main(["apply", cli.BASE]), 0)
            self.assertEqual(self.state(), expected)
        with patch.object(cli, "PACK", self.work / "missing"), patch.object(f, "build") as build:
            self.assertEqual(cli.main(["restore"]), 0)
            self.assertEqual(self.state()["digest"], f.digest(self.a))
            self.assertEqual(cli.main(["restore"]), 0)
            self.assertEqual(self.state(), expected)
            build.assert_not_called()
        self.assertEqual((self.a / "assets/chunk.js").read_text(), "A")

    def test_build_failure_and_failed_exchange_keep_old(self):
        f.activate(self.root, self.a)
        before = self.state()
        with patch.object(f, "build", side_effect=OSError("build failed")):
            self.assertEqual(cli.main(["apply", cli.BASE]), 2)
        self.assertEqual(self.state(), before)
        real = f._switch

        def fail_swap(src, dst, replace):
            if replace:
                raise OSError("locked")
            real(src, dst, replace)

        with patch.object(f, "_switch", side_effect=fail_swap), self.assertRaises(OSError):
            f.activate(self.root, self.b)
        self.assertEqual(self.state(), before)
        self.assertEqual(f.digest(self.root / before["digest"]), before["digest"])

    def test_restore_with_ascii_output_still_reports_success(self):
        f.activate(self.root, self.a)
        f.activate(self.root, self.b)
        output = io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict")
        with redirect_stdout(output), redirect_stderr(io.StringIO()) as warnings:
            result = cli.main(["restore"])
        self.assertEqual(self.state()["digest"], f.digest(self.a))
        self.assertEqual(self.state()["previous"], f.digest(self.b))
        self.assertEqual(result, 0, warnings.getvalue())
        self.assertIn("已切換", warnings.getvalue())

    def test_ascii_only_console_gets_readable_restore_warning(self):
        f.activate(self.root, self.a)
        f.activate(self.root, self.b)
        stream = io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict")
        with redirect_stdout(stream), redirect_stderr(stream):
            self.assertEqual(cli.main(["restore"]), 0)
        self.assertIn(b"Do not retry restore", stream.buffer.getvalue())
        self.assertEqual(self.state()["digest"], f.digest(self.a))

    def test_restore_with_full_stdout_does_not_fail_at_python_shutdown(self):
        f.activate(self.root, self.a)
        f.activate(self.root, self.b)
        entry = """
from pathlib import Path
import sys
from scripts import prepare, zh_tw
prepare.WORK = Path(sys.argv[1])
raise SystemExit(zh_tw.main(["restore"]))
"""
        with open("/dev/full", "wb") as full:
            result = subprocess.run([sys.executable, "-B", "-c", entry, str(self.work)],
                                    cwd=prepare.ROOT, stdout=full, stderr=subprocess.PIPE)
        self.assertEqual(self.state()["digest"], f.digest(self.a))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("已切換".encode(), result.stderr)

    @staticmethod
    def cleanup_failure():
        cleanup = TemporaryDirectory.cleanup

        def fail_after_cleanup(staging):
            cleanup(staging)
            raise OSError("simulated cleanup failure")

        return patch.object(TemporaryDirectory, "cleanup", fail_after_cleanup)

    def test_apply_cleanup_error_after_exchange_is_a_warning(self):
        f.activate(self.root, self.a)
        with patch.object(f, "build", return_value=self.b), redirect_stderr(io.StringIO()) as warnings:
            with self.cleanup_failure():
                result = cli.main(["apply", cli.BASE])
        self.assertEqual(self.state()["digest"], f.digest(self.b))
        self.assertEqual(self.state()["previous"], f.digest(self.a))
        self.assertEqual(result, 0, warnings.getvalue())
        self.assertIn("simulated cleanup failure", warnings.getvalue())
        self.assertIn("警告", warnings.getvalue())
        self.assertEqual(cli.main(["restore"]), 0)
        self.assertEqual(self.state()["digest"], f.digest(self.a))

    def test_cleanup_warning_does_not_hide_switch_failure(self):
        f.activate(self.root, self.a)
        f.activate(self.root, self.b)
        before = self.state()
        with (patch.object(f, "_switch", side_effect=OSError("rename failed")),
              self.cleanup_failure(),
              redirect_stderr(io.StringIO()) as errors):
            self.assertEqual(cli.main(["restore"]), 2)
        self.assertIn("rename failed", errors.getvalue())
        self.assertIn("simulated cleanup failure", errors.getvalue())
        self.assertNotIn("已切換", errors.getvalue())
        self.assertEqual(self.state(), before)

    def test_broken_backup_and_changed_current_stop(self):
        f.activate(self.root, self.a)
        f.activate(self.root, self.b)
        before = self.state()
        (self.root / before["previous"] / "extra").write_text("unknown")
        self.assertEqual(cli.main(["restore"]), 2)
        self.assertEqual(self.state(), before)
        target = self.active / "assets/chunk.js"
        target.write_text("user edit")
        with self.assertRaises(ValueError):
            f.activate(self.root, self.a)
        self.assertEqual(cli.main(["restore"]), 2)
        self.assertEqual(target.read_text(), "user edit")

    def test_manifest_order_is_not_a_new_release_but_integrity_is_byte_exact(self):
        f.activate(self.root, self.a)
        manifest = self.b / ".vite/manifest.json"
        manifest.parent.mkdir()
        manifest.write_text('{"x":[1,2],"y":true}')
        f.activate(self.root, self.b)
        before = self.state()
        manifest.write_text('{"y":true,"x":[1,2]}')
        self.assertNotEqual(f.digest(self.b), before["digest"])
        f.activate(self.root, self.b)
        self.assertEqual(self.state(), before)
        manifest.write_text('{"y":true,"x":[2,1]}')
        f.activate(self.root, self.b)
        self.assertEqual(self.state()["previous"], before["digest"])
        backup = self.root / before["digest"] / ".vite/manifest.json"
        backup.write_text('{"y":true,"x":[1,2]}')
        self.assertEqual(cli.main(["restore"]), 2)
        self.assertEqual(self.state()["previous"], before["digest"])

    def test_reject_unmanaged_directory_links_and_path_escape(self):
        self.active.mkdir()
        with self.assertRaises(ValueError):
            f.activate(self.root, self.a)
        self.active.rmdir()
        self.active.symlink_to(self.b)
        with self.assertRaises(ValueError):
            f.activate(self.root, self.a)
        self.active.unlink()
        (self.b / "assets/link").symlink_to(self.a)
        with self.assertRaises(ValueError):
            f.activate(self.root, self.b)
        f.activate(self.root, self.a)
        state = self.state()
        state["previous"] = "../A"
        (self.active / f.MARKER).write_text(json.dumps(state))
        self.assertEqual(cli.main(["restore"]), 2)
        self.assertEqual(f.digest(self.active), f.digest(self.a))

    def test_lock_conflict_rejected_before_build(self):
        with f.locked(self.work), patch.object(f, "build") as build:
            self.assertEqual(cli.main(["apply", cli.BASE]), 2)
            self.assertEqual(cli.main(["restore"]), 2)
            build.assert_not_called()
