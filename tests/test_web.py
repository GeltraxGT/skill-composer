"""UI contract tests for slice B (web/). No network, stdlib only.

These pin the CONTRACT.md web-UI promises: vanilla files, no external
resources, immediate loading skeleton, designed empty/error/no-match
states, hybrid BM25 + TF-IDF retrieval with evidence, phase assignment,
conflicts, Blob downloads of SKILL.md/plan.md, gallery, ?task= support,
keyboard operability, prefers-reduced-motion, honest no-LLM label.
"""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"


def read(name):
    return (WEB / name).read_text(encoding="utf-8")


class WebFilesTest(unittest.TestCase):
    def test_web_files_exist_and_nonempty(self):
        for name in ("index.html", "composer.css", "composer.js"):
            path = WEB / name
            self.assertTrue(path.is_file(), f"missing web/{name}")
            self.assertGreater(path.stat().st_size, 500, f"web/{name} suspiciously small")

    def test_html_links_only_local_css_and_js(self):
        html = read("index.html")
        self.assertIn('href="composer.css"', html)
        self.assertIn('src="composer.js"', html)

    def test_no_external_resources(self):
        """No CDN fonts/scripts/styles/images anywhere in web/."""
        html, css, js = read("index.html"), read("composer.css"), read("composer.js")
        # No external src/href resources in HTML (anchors to Skill-Info are
        # generated at runtime from catalogue data, not hard-coded here).
        self.assertNotRegex(html, r'(?:src|href)\s*=\s*["\']https?://')
        self.assertNotRegex(html, r'(?:src|href)\s*=\s*["\']//')
        # No CSS imports or remote url()s.
        self.assertNotIn("@import", css)
        self.assertNotRegex(css, r"url\(\s*['\"]?https?://")
        # JS fetches only the two relative contract paths, never absolute URLs.
        fetches = re.findall(r"fetch\(\s*([A-Za-z_]+|['\"][^'\"]+['\"])", js)
        self.assertTrue(fetches, "expected fetch calls for catalogue/demos")
        self.assertNotRegex(js, r"fetch\(\s*['\"]https?://")
        self.assertIn('"../data/catalogue.json"', js)
        self.assertIn('"../demos/index.json"', js)
        # No hard-coded external URLs at all in JS (skill links come from data).
        self.assertNotRegex(js, r"https?://")


class WebStructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read("index.html")
        cls.css = read("composer.css")
        cls.js = read("composer.js")

    def test_honest_header_label(self):
        self.assertIn("Retrieval + template composition — no LLM", self.html)

    def test_required_element_ids(self):
        for element_id in (
            "task-form", "task-input", "top-n", "compose-button",
            "catalogue-status", "catalogue-status-text", "status-region",
            "loading-skeleton", "error-state", "error-message", "retry-button",
            "empty-state", "no-match-state", "no-match-message",
            "results", "results-heading", "results-summary",
            "conflicts-section", "conflicts-list", "phases",
            "download-skill", "download-plan",
            "gallery-heading", "gallery-list", "gallery-empty",
        ):
            self.assertIn(f'id="{element_id}"', self.html, f"missing #{element_id}")

    def test_loading_skeleton_is_immediate_not_hidden(self):
        """Skeleton ships visible in HTML so the page is never blank."""
        match = re.search(r'<div id="loading-skeleton"[^>]*>', self.html)
        self.assertIsNotNone(match)
        self.assertNotRegex(match.group(0), r"\shidden[\s>]")
        self.assertIn("skeleton", self.css)

    def test_designed_states_start_hidden(self):
        for state_id in ("error-state", "empty-state", "no-match-state", "results"):
            match = re.search(rf'<div id="{state_id}"[^>]*>', self.html)
            self.assertIsNotNone(match, state_id)
            self.assertRegex(match.group(0), r"\shidden[\s>]", f"#{state_id} should start hidden")

    def test_example_tasks_present(self):
        examples = re.findall(r'class="example-task"[^>]*data-task="([^"]+)"', self.html)
        self.assertGreaterEqual(len(examples), 3)
        self.assertTrue(all(len(task) > 20 for task in examples))

    def test_keyboard_operable(self):
        # Real form + labelled textarea + native buttons + skip link +
        # visible focus + Ctrl/Cmd+Enter shortcut.
        self.assertIn("<form", self.html)
        self.assertIn('<label for="task-input">', self.html)
        self.assertIn('class="skip-link"', self.html)
        self.assertIn(":focus-visible", self.css)
        self.assertIn("ctrlKey", self.js)
        self.assertIn("metaKey", self.js)
        self.assertIn('addEventListener("submit"', self.js)

    def test_reduced_motion_respected(self):
        self.assertIn("prefers-reduced-motion", self.css)

    def test_status_never_colour_only(self):
        # States carry icon glyphs + words, and results announce via aria-live.
        self.assertIn('aria-live="polite"', self.html)
        for glyph in ("✓", "✕", "△", "○"):
            self.assertIn(glyph, self.html + self.js)
        self.assertIn("in conflict", self.js)
        self.assertIn("score ", self.js)


class RetrievalLogicTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = read("composer.js")

    def test_hybrid_bm25_tfidf_markers(self):
        for marker in ("BM25", "TF-IDF", "cosine", "buildIndex", "retrieve",
                       "FIELD_WEIGHTS", "idf"):
            self.assertIn(marker, self.js, marker)
        # Retrieval fields per contract: name/category/description/how.
        for field in ("name", "category", "description", "how"):
            self.assertRegex(self.js, rf"\b{field}\s*:", field)

    def test_evidence_terms_and_excerpt(self):
        for marker in ("evidenceFor", "evidence", "terms", "excerpt"):
            self.assertIn(marker, self.js, marker)

    def test_deterministic_tie_break_documented(self):
        self.assertIn("Deterministic", self.js)
        self.assertRegex(self.js, r"score desc, name asc, path asc")

    def test_no_match_threshold(self):
        self.assertIn("no-match", self.js)
        self.assertIn("Honest no-match", self.js)


class WorkflowLogicTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = read("composer.js")

    def test_phases_in_contract_order(self):
        match = re.search(r'var PHASES = \[([^\]]+)\]', self.js)
        self.assertIsNotNone(match)
        phases = re.findall(r'"(\w+)"', match.group(1))
        self.assertEqual(
            phases,
            ["discover", "design", "build", "verify", "ship", "operate"],
        )

    def test_phase_cue_rules_documented(self):
        for marker in ("PHASE_CUES", "assignPhase", "category + keyword cues"):
            self.assertIn(marker, self.js, marker)

    def test_conflicts_flagged_never_dropped(self):
        for marker in ("findConflicts", "near-duplicate", "same phase",
                       "never silently dropped"):
            self.assertIn(marker, self.js, marker)

    def test_composition_shape_markers(self):
        for marker in ("catalogue_count", "phases", "conflicts", "rationale",
                       "generated", "inputs", "outputs", "template-derived"):
            self.assertIn(marker, self.js, marker)


class DownloadAndGalleryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = read("composer.js")

    def test_blob_downloads(self):
        for marker in ("new Blob", "URL.createObjectURL", "downloadText",
                       '"SKILL.md"', '"plan.md"'):
            self.assertIn(marker, self.js, marker)

    def test_generated_skill_md_structure(self):
        for marker in ("generateSkillMd", "name: composed-", "description:",
                       "## Purpose", "## Workflow", "Why selected",
                       "## Conflicts & resolutions", "## Provenance",
                       "licence"):
            self.assertIn(marker, self.js, marker)

    def test_generated_plan_structure(self):
        for marker in ("generatePlanMd", "## Rationale",
                       "## Workflow checklist", "## Conflicts to resolve",
                       "## Provenance"):
            self.assertIn(marker, self.js, marker)

    def test_gallery_graceful_when_absent(self):
        for marker in ("renderGallery", "DEMOS_INDEX_URL", "gallery-empty",
                       "graceful"):
            self.assertIn(marker, self.js, marker)

    def test_task_query_param_auto_compose(self):
        self.assertIn("URLSearchParams", self.js)
        self.assertIn('params.get("task")', self.js)
        self.assertIn("pendingTask", self.js)

    def test_catalogue_fetch_failure_error_state(self):
        self.assertIn("loadCatalogue", self.js)
        self.assertIn("error-state", self.js)
        self.assertIn("retry-button", self.js)
        self.assertRegex(self.js, r"\.catch\(")

    def test_skill_links_validated_and_escaped(self):
        # Catalogue data is untrusted: escape HTML, validate link host.
        self.assertIn("escapeHtml", self.js)
        self.assertIn("safeSkillUrl", self.js)
        self.assertIn('parsed.hostname === "github.com"', self.js)
        self.assertIn("Open in Skill-Info", self.js)


class PrototypeMapRegressionTest(unittest.TestCase):
    """Issue #7: a stem colliding with Object.prototype ("constructors"
    -> "constructor") must not poison retrieval. Plain {} maps read the
    inherited constructor function, turning lengths/scores into NaN and
    filtering out every candidate; token-keyed maps must therefore be
    null-prototype (Object.create(null))."""

    @classmethod
    def setUpClass(cls):
        cls.js = read("composer.js")

    def test_token_keyed_maps_are_null_prototype(self):
        for declaration in (
            "var STOPWORDS = Object.create(null);",
            "var tf = Object.create(null);",
            "var df = Object.create(null);",
            "var idf = Object.create(null);",
            "var queryDisplay = Object.create(null);",
            "var PHASE_CUE_STEMS = Object.create(null);",
            "PHASE_CUE_STEMS[phase] = Object.create(null);",
            "seen = Object.create(null);",
            "var set = Object.create(null);",
            "var conflicted = Object.create(null);",
        ):
            self.assertIn(declaration, self.js, declaration)

    @unittest.skipUnless(shutil.which("node"), "node not available")
    def test_constructors_token_does_not_poison_retrieval(self):
        script = """
const composer = require(process.argv[1]);
const skills = [
  { name: "dart-code-review", category: "Code/Backend", also_fits: [],
    description: "Review Dart constructors, toString and hasOwnProperty usage in classes.",
    how: "Check constructors and toString overrides.", url: "", path: "a" },
  { name: "react-dashboard", category: "Code/Frontend-UI", also_fits: [],
    description: "Build accessible React dashboards with charts.",
    how: "Build React dashboard components and test accessibility.",
    url: "", path: "b" },
  { name: "video-editor", category: "Video", also_fits: [],
    description: "Edit travel videos with motion graphics and captions.",
    how: "Edit video, add captions.", url: "", path: "c" }
];
const index = composer.buildIndex(skills);
const names = (task) =>
  composer.retrieve(index, task, 12).map((r) => r.skill.name);
const composition =
  composer.compose(index, "build an accessible React dashboard with charts", 12);
console.log(JSON.stringify({
  avgLength: index.avgLength,
  constructorDf: index.df["constructor"],
  dashboard: names("build an accessible React dashboard with charts"),
  constructors: names("review dart constructors"),
  nonsense: names("zorblax quux flibberty gibbet"),
  composed: composition
    ? composition.phases.flatMap((p) => p.skills.map((s) => s.name))
    : null
}));
"""
        result = subprocess.run(
            ["node", "-e", script, str(WEB / "composer.js")],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        # Finite lengths: the NaN poisoning is gone.
        self.assertIsInstance(out["avgLength"], (int, float))
        self.assertEqual(out["constructorDf"], 1)
        # An unrelated task still ranks, and the poisoned skill itself is
        # findable by the very term that used to break the index.
        self.assertEqual(out["dashboard"], ["react-dashboard"])
        self.assertEqual(out["constructors"], ["dart-code-review"])
        self.assertEqual(out["nonsense"], [])
        self.assertEqual(out["composed"], ["react-dashboard"])


if __name__ == "__main__":
    unittest.main()
