import json
import os
import unittest
from pathlib import Path

from scripts import prepare as p


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = p.WORK / p.BUILD
        cls.english = p.read_json(cls.tree / p.CATALOGS / "en.json")
        cls.tw = p.read_json(p.ROOT / "locales/zh-TW.json")
        cls.terms = p.read_json(p.ROOT / "glossary/taiwan-terms.json")

    def test_catalog_and_terms(self):
        p.validate(self.english, self.tw, self.terms)
        self.assertEqual(len(self.english), 11905)
        baseline = p.read_json(p.ROOT / "locales/phase1/zh-TW.json")
        built = p.read_json(self.tree / p.CATALOGS / "zh-TW.json")
        if "T3_TW_BUILD" in os.environ:
            self.assertEqual(built, self.tw)
        else:
            self.assertIn(built, (baseline, self.tw))
        self.assertEqual(self.english.keys(), self.tw.keys())
        translated_text = {self.english[k] for k in self.tw if isinstance(self.english[k], str)}
        self.assertFalse(set(self.terms) - translated_text)
        self.assertEqual(self.tw["4289aa2fe13992f5"], "語言")
        self.assertEqual(self.tw["921adb918d97c345"], ["將重設以下項目：", ["settings"], "。"])
        self.assertNotIn("86e2b95d33827ca8", baseline)
        self.assertEqual(self.tw["86e2b95d33827ca8"], "語音設定")

    def test_native_selection_and_original_locales(self):
        config = p.read_json(self.tree / p.CONFIG)
        self.assertEqual(config["defaultLocale"], "en")
        self.assertEqual(config["locales"], [
            "de", "es", "fr", "ja", "ko", "pl", "pt-BR", "ru", "sv", "zh", "zh-TW"
        ])
        names = (self.tree / p.NAMES).read_text()
        self.assertEqual(names.count('native: "繁體中文（台灣）"'), 1)
        self.assertEqual(names.count('native: "中文（简体）"'), 1)
        self.assertEqual(p.read_json(self.tree / p.CATALOGS / "zh.json")["4289aa2fe13992f5"], "语言")

    def test_rejects_wrong_keys_terms_and_placeholders(self):
        for invalid in [
            {"unknown": "新增"},
            {"4289aa2fe13992f5": "语言"},
            {"4289aa2fe13992f5": " "},
            {"921adb918d97c345": ["重設", ["other"]]},
            {"921adb918d97c345": ["重設", ["settings"], ["settings"]]},
            {"921adb918d97c345": "重設"},
            {"921adb918d97c345": ["重設", {"i": 1}]},
        ]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                p.validate(self.english, invalid, self.terms)
        with self.assertRaises(ValueError):
            json.loads('{"id":"設定","id":"語言"}', object_pairs_hook=p.unique_keys)

    def test_rejects_other_archives_or_existing_destinations(self):
        with self.assertRaises(ValueError):
            p.verify_archive(Path(__file__))
        with self.assertRaises(FileExistsError):
            p.prepare(p.BUILD)
        with self.assertRaises(ValueError):
            p.prepare("../elsewhere")


if __name__ == "__main__":
    unittest.main()
