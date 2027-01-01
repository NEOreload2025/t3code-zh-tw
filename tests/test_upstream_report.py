import unittest
from unittest.mock import patch

from scripts import upstream_report


class UpstreamReportTests(unittest.TestCase):
    def test_catalog_changes_include_same_id_edits(self):
        a, b, c = "a" * 16, "b" * 16, "c" * 16
        result = upstream_report.compare_catalogs({a: "Old", b: "Gone"}, {a: "New", c: "Added"})
        self.assertEqual(result["added"], {c: "Added"})
        self.assertEqual(result["removed"], {b: "Gone"})
        self.assertEqual(result["changed"], {a: {"before": "Old", "after": "New"}})

    def test_wrong_or_retargeted_release_is_rejected(self):
        releases = [
            b'{"tag_name":"v0.1.18","draft":false,"prerelease":false}',
            b'{"sha":"' + b"0" * 40 + b'"}',
        ]
        with patch.object(upstream_report, "get", side_effect=releases):
            with self.assertRaisesRegex(ValueError, "no longer points"):
                upstream_report.run(__import__("pathlib").Path("unused"))


if __name__ == "__main__":
    unittest.main()
