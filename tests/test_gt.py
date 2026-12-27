import unittest

from scripts import prepare as p


class StructureTests(unittest.TestCase):
    def check(self, source, tw):
        p.validate({"id": source}, {"id": tw}, {"Save": "儲存"})

    def test_reorder_and_empty_branches(self):
        self.check([["a"], " to ", ["b"]], [["b"], " 的來源為 ", ["a"]])
        self.check([["label"], " ", ["elapsed"]], [["label"], " ", ["elapsed"]])
        self.check([["count", "plural", {"=0": "", "other": [0, " files"]}]],
                   [["count", "plural", {"other": [0, " 個檔案"], "=0": ""}]])
        self.check([{"t": "span", "i": 1, "c": "It is "}, {"i": 2, "v": "v"}],
                   [{"i": 2, "v": "v"}, {"t": "span", "i": 1, "c": " 是"}])

    def test_branch_scope(self):
        branches = {"one": [["a"]], "other": [["b"]]}
        src = [["n", "selectordinal", branches]]
        for bad in [
            [["n", "selectordinal", {"one": [["b"]], "other": [["a"]]}]],
            [["n", "selectordinal", {"other": [["b"]]}]],
            [["m", "selectordinal", branches]], [["n", "select", branches]],
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.check(src, bad)

    def test_element_and_literal_integrity(self):
        src = [{"t": "Plural", "i": 1, "d": {"t": "p", "b": {"one": "file", "other": [0, " files"]}}}]
        for bad in (
            [{"t": "Plural", "i": 1, "d": {"t": "p", "b": {"one": "檔案", "other": [1, " 筆"]}}}],
            [{"t": "Select", "i": 1, "d": src[0]["d"]}],
            [{"t": "Plural", "i": True, "d": src[0]["d"]}],
            [{"t": "Plural", "i": 2, "d": src[0]["d"]}],
            [{"t": "Plural", "i": 1, "d": {"t": "p", "b": {"one": " ", "other": [0, " 筆"]}}}],
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.check(src, bad)
        for a,b in [
            ({"i": 2, "v": "n"}, {"i": 2, "v": "v"}),
            ({"t": "code", "i": 1, "c": "t3.json"}, {"t": "code", "i": 1, "c": "x"}),
            ({"t": "code", "i": 1, "c": ["t3 ", ["n"]]}, {"t": "code", "i": 1, "c": ["x ", ["n"]]}),
            ({"t": "a", "i": 1, "c": "Go"}, {"t": "a", "i": 1, "c": "前往", "href": "bad"}),
        ]:
            with self.subTest(b=b), self.assertRaises(ValueError):
                self.check([a], [b])
