"""Contract tests for the shipped catalogue snapshot (slice C).

data/catalogue.json is generated from GeltraxGT/Skill-Info know.md; see
data/README.md for regeneration. These tests pin the CONTRACT.md schema and
the licence gates: metadata/links only, no React Bits source, no font
binaries, no component/inspiration/appendix entries.
"""

import collections
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "data" / "catalogue.json"
URL_PREFIX = "https://github.com/GeltraxGT/Skill-Info/tree/main/"
SKILL_FIELDS = {
    "name",
    "category",
    "also_fits",
    "path",
    "description",
    "how",
    "license",
    "url",
}
# Markers of licence-gated or non-skill content that must never be embedded.
GATED_MARKERS = [
    "React Bits",
    "Components/",
    "Inspiration/",
    "Fontshare",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    "Appendix",
]


class CatalogueDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = CATALOGUE.read_text(encoding="utf-8")
        cls.data = json.loads(cls.raw)
        cls.skills = cls.data["skills"]

    def test_catalogue_exists_and_count_matches(self):
        self.assertTrue(CATALOGUE.is_file())
        self.assertEqual(self.data["generated_from"], "GeltraxGT/Skill-Info know.md")
        self.assertEqual(self.data["count"], len(self.skills))
        self.assertGreaterEqual(self.data["count"], 700)

    def test_skill_schema(self):
        for skill in self.skills:
            with self.subTest(skill=skill.get("name")):
                self.assertEqual(set(skill), SKILL_FIELDS)
                for field in ("name", "category", "path", "description", "how",
                              "license", "url"):
                    self.assertIsInstance(skill[field], str)
                    self.assertTrue(skill[field].strip(), field)
                self.assertIsInstance(skill["also_fits"], list)
                for category in skill["also_fits"]:
                    self.assertIsInstance(category, str)
                    self.assertTrue(category.strip())

    def test_names_and_paths_unique(self):
        for key in ("name", "path"):
            counts = collections.Counter(skill[key] for skill in self.skills)
            duplicates = sorted(k for k, n in counts.items() if n > 1)
            self.assertEqual(duplicates, [], f"duplicate {key}s: {duplicates}")

    def test_urls_point_to_skill_info(self):
        for skill in self.skills:
            with self.subTest(skill=skill["name"]):
                self.assertTrue(skill["url"].startswith(URL_PREFIX), skill["url"])
                self.assertTrue(
                    skill["url"].endswith("/" + skill["path"].rstrip("/").split("/")[-1]),
                    skill["url"],
                )
                self.assertTrue(skill["path"].startswith(skill["category"] + "/"))

    def test_categories_non_empty(self):
        counts = collections.Counter(skill["category"] for skill in self.skills)
        self.assertGreaterEqual(len(counts), 10)
        for category, count in counts.items():
            self.assertTrue(category.strip())
            self.assertGreater(count, 0, category)
        known = set(counts)
        for skill in self.skills:
            for category in skill["also_fits"]:
                self.assertIn(category, known, skill["name"])

    def test_no_licence_gated_content(self):
        for marker in GATED_MARKERS:
            self.assertNotIn(marker, self.raw, f"gated marker present: {marker}")

    def test_known_skills_present(self):
        by_name = {skill["name"]: skill for skill in self.skills}
        expected = {
            "accessibility": ("Code/Frontend-UI", "WCAG"),
            "diagnosing-bugs": ("Code/Testing-QA", "Diagnosis loop"),
            "remotion-best-practices": ("Video", "Remotion"),
        }
        for name, (category, description_marker) in expected.items():
            with self.subTest(skill=name):
                self.assertIn(name, by_name)
                self.assertEqual(by_name[name]["category"], category)
                self.assertIn(description_marker, by_name[name]["description"])


if __name__ == "__main__":
    unittest.main()
