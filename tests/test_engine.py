"""Engine tests: catalogue parsing, retrieval, workflow, generation, CLI.

Small inline fixtures only; no network.
"""

import json
import re
import tempfile
import unittest
from pathlib import Path

from unittest import mock

from composer.catalogue import (
    fetch_know_md,
    load_catalogue,
    parse_know_md,
    write_catalogue,
)
from composer.cli import main as cli_main
from composer.generate import composed_name, render_plan_md, render_skill_md
from composer.retrieval import rank, stem, tokenise
from composer.workflow import PHASES, assign_phase, compose

KNOW_FIXTURE = """\
# know.md — the complete index

## Contents

Skills and things.

## Code/Frontend-UI (2 skills)

### accessibility

**Path:** `Code/Frontend-UI/accessibility/` · **Size:** 1 files, 7 KB · **License:** MIT (ECC upstream)

**What it does:** Design and audit accessible UI to WCAG 2.2 AA. Keyboard navigation and screen-reader support.

**How it works:** Perceivable, Operable, Understandable, Robust.

**Contents:** SKILL.md only

**Source:** ECC

### accessibility-test-plan

**Path:** `Code/Frontend-UI/accessibility-test-plan/` · **Also fits:** Code/Testing-QA, Design · **Size:** 1 files, 2 KB · **License:** MIT

**What it does:** Plan accessibility testing with assistive technologies.

**How it works:** Participant criteria and session protocol.

**Contents:** SKILL.md only

**Source:** ui-skills

## Code/Testing-QA (1 skills)

### unit-testing

**Path:** `Code/Testing-QA/unit-testing/` · **Size:** 2 files, 3 KB

**What it does:** Write unit tests for backend services.

**How it works:** Arrange, act, assert.

**Contents:** SKILL.md only

**Source:** local

## Components: Motion Brew (101 items)

### shiny-card

**Path:** `Components/Motion-Brew/shiny-card/`

**What it does:** A component, not a skill.

## Inspiration: Fontshare fonts (36 OFL in repo, 64 index-only)

### some-font

**What it does:** A font, not a skill.

## Appendix: Muse system skills (not in this repo)

### system-skill

**What it does:** Appendix only, excluded.
"""


def skill(name, category, description, how="", license="MIT", also_fits=None):
    return {
        "name": name,
        "category": category,
        "also_fits": also_fits or [],
        "path": f"{category}/{name}/",
        "description": description,
        "how": how,
        "license": license,
        "url": f"https://github.com/GeltraxGT/Skill-Info/tree/main/{category}/{name}",
    }


SKILLS = [
    skill(
        "user-research", "Research-Writing",
        "Interview users and research requirements for a dashboard product.",
    ),
    skill(
        "brand-identity", "Design",
        "Design a brand identity with typography, colour palette and layout.",
    ),
    skill(
        "react-dashboard", "Code/Frontend-UI",
        "Build a React dashboard with charts, accessible tables and filters.",
        how="Components, state and data fetching for dashboard pages.",
    ),
    skill(
        "react-testing", "Code/Testing-QA",
        "Test React dashboard components with unit tests and accessibility checks.",
    ),
    skill(
        "deploy-pipeline", "Code/DevOps-Cloud",
        "Deploy a web dashboard release through a CI pipeline.",
    ),
    skill(
        "monitoring-ops", "Code/DevOps-Cloud",
        "Monitor a live dashboard, observability dashboards and incident response.",
    ),
    skill(
        "sourdough-baking", "Life-Productivity",
        "Bake sourdough bread with a starter and a Dutch oven.",
    ),
]


class CatalogueParseTest(unittest.TestCase):
    def test_parses_only_skills_sections(self):
        skills = parse_know_md(KNOW_FIXTURE)
        self.assertEqual(
            [s["name"] for s in skills],
            ["accessibility", "accessibility-test-plan", "unit-testing"],
        )

    def test_entry_fields(self):
        skills = {s["name"]: s for s in parse_know_md(KNOW_FIXTURE)}
        entry = skills["accessibility"]
        self.assertEqual(entry["category"], "Code/Frontend-UI")
        self.assertEqual(entry["path"], "Code/Frontend-UI/accessibility/")
        self.assertEqual(entry["also_fits"], [])
        self.assertEqual(entry["license"], "MIT (ECC upstream)")
        self.assertIn("WCAG 2.2 AA", entry["description"])
        self.assertIn("Perceivable", entry["how"])
        self.assertEqual(
            entry["url"],
            "https://github.com/GeltraxGT/Skill-Info/tree/main/"
            "Code/Frontend-UI/accessibility",
        )

    def test_also_fits_and_missing_license(self):
        skills = {s["name"]: s for s in parse_know_md(KNOW_FIXTURE)}
        self.assertEqual(
            skills["accessibility-test-plan"]["also_fits"],
            ["Code/Testing-QA", "Design"],
        )
        self.assertEqual(skills["unit-testing"]["category"], "Code/Testing-QA")
        self.assertEqual(skills["unit-testing"]["license"], "")

    def test_fetch_know_md_uses_urllib(self):
        response = mock.MagicMock()
        response.read.return_value = KNOW_FIXTURE.encode("utf-8")
        response.__enter__.return_value = response
        with mock.patch(
            "composer.catalogue.urllib.request.urlopen", return_value=response
        ) as urlopen:
            text = fetch_know_md("https://example.invalid/know.md")
        self.assertIn("accessibility", text)
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://example.invalid/know.md")

    def test_empty_and_garbage_text(self):
        self.assertEqual(parse_know_md(""), [])
        self.assertEqual(parse_know_md("# hi\n\nno sections here\n"), [])

    def test_write_and_load_round_trip(self):
        skills = parse_know_md(KNOW_FIXTURE)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "data" / "catalogue.json"
            write_catalogue(skills, out)
            envelope = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(envelope["count"], 3)
            self.assertEqual(
                envelope["generated_from"], "GeltraxGT/Skill-Info know.md"
            )
            self.assertEqual(load_catalogue(out), skills)

    def test_load_bare_list_and_rejects_bad_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            bare = Path(tmp) / "bare.json"
            bare.write_text(json.dumps(SKILLS), encoding="utf-8")
            self.assertEqual(load_catalogue(bare), SKILLS)
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"nope": []}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_catalogue(bad)


class RetrievalTest(unittest.TestCase):
    def test_tokenise_stopwords_and_stemming(self):
        self.assertEqual(
            tokenise("The Testing of Dashboards!"),
            ["test", "dashboard"],
        )

    def test_relevance_and_evidence(self):
        results = rank("build a React dashboard with charts", SKILLS, top=3)
        self.assertTrue(results)
        self.assertEqual(results[0]["name"], "react-dashboard")
        self.assertGreater(results[0]["score"], 0)
        self.assertIn("react", results[0]["evidence"]["terms"])
        self.assertIn("dashboard", results[0]["evidence"]["terms"])
        self.assertIn("dashboard", results[0]["evidence"]["excerpt"].lower())
        names = [r["name"] for r in results]
        self.assertNotIn("sourdough-baking", names)

    def test_deterministic_and_tie_break_by_name(self):
        twins = [
            skill("beta-tool", "Design", "Design layouts and typography."),
            skill("alpha-tool", "Design", "Design layouts and typography."),
        ]
        first = rank("design typography layouts", twins, top=None)
        second = rank("design typography layouts", list(reversed(twins)), top=None)
        self.assertEqual(
            [r["name"] for r in first], ["alpha-tool", "beta-tool"]
        )
        self.assertEqual(
            [(r["name"], r["score"]) for r in first],
            [(r["name"], r["score"]) for r in second],
        )

    def test_no_overlap_and_empty_query(self):
        self.assertEqual(rank("zorblax quux", SKILLS), [])
        self.assertEqual(rank("", SKILLS), [])
        self.assertEqual(rank("the and of", SKILLS), [])
        self.assertEqual(rank("dashboard", []), [])

    def test_js_stemmer_and_stopwords(self):
        # Mirrors stem()/STOPWORDS in web/composer.js (slice B).
        self.assertEqual(
            [stem(word) for word in (
                "accessibility", "accessible", "animation", "testing",
                "dashboards", "categories", "classes", "status",
            )],
            ["access", "access", "animate", "test",
             "dashboard", "category", "class", "statu"],
        )
        self.assertEqual(tokenise("make it via the set up per"), ["make"])

    def test_js_parity_scores(self):
        # Expected values produced by running the merged JS retrieval
        # (web/composer.js buildIndex/retrieve under node) on this exact
        # mini-catalogue; Python must reproduce them (rounded to 6dp).
        mini = [
            skill(
                "react-dashboard", "Code/Frontend-UI",
                "Build a React dashboard with charts, accessible tables "
                "and filters.",
                how="Components, state and data fetching for dashboard pages.",
                also_fits=["Design"],
            ),
            skill(
                "brand-identity", "Design",
                "Design a brand identity with typography, colour palette "
                "and layout.",
                how="Logo systems and brand guidelines.",
            ),
            skill(
                "react-testing", "Code/Testing-QA",
                "Test React dashboard components with unit tests and "
                "accessibility checks.",
                how="Arrange, act, assert.",
                also_fits=["Code/Frontend-UI"],
            ),
            skill(
                "sourdough-baking", "Life-Productivity",
                "Bake sourdough bread with a starter and a Dutch oven.",
                how="Fermentation and scoring.",
            ),
        ]
        results = rank("build a React dashboard with charts", mini, top=5)
        self.assertEqual(
            [(r["name"], r["score"], r["bm25"], r["cosine"]) for r in results],
            [
                ("react-dashboard", 0.843309, 5.214834, 0.608273),
                ("react-testing", 0.287552, 1.961265, 0.154741),
            ],
        )
        # Evidence terms rarest first, in the user's own words.
        self.assertEqual(
            results[0]["evidence"]["terms"],
            ["build", "charts", "dashboard", "react"],
        )
        results = rank("design brand typography", mini, top=5)
        self.assertEqual(
            [(r["name"], r["score"]) for r in results],
            [("brand-identity", 0.848718)],
        )

    def test_constructors_token_is_ordinary(self):
        # "constructors" stems to "constructor"; in the JS this poisoned
        # plain-object tf/df maps via Object.prototype (avgLength NaN,
        # every retrieve returned []).  Python must treat it as a normal
        # term; the JS side needs null-prototype maps to match.
        skills = [
            skill(
                "dart-review", "Code/Mobile",
                "Review Dart constructors and widget trees.",
            ),
            skill(
                "sourdough-baking", "Life-Productivity",
                "Bake sourdough bread with a starter.",
            ),
        ]
        results = rank("review dart constructors", skills)
        self.assertTrue(results)
        self.assertEqual(results[0]["name"], "dart-review")
        self.assertIn("constructors", results[0]["evidence"]["terms"])

    def test_single_common_term_guard(self):
        # Best hit matches one term present in >25% of the catalogue and
        # not in its name: honest no-match, as in the JS.
        common = [
            skill(f"{name}-tool", "Design", "Dashboard tooling for teams.")
            for name in ("alpha", "beta", "gamma", "delta")
        ]
        self.assertEqual(rank("dashboard", common), [])
        # Same term in the best skill's name is a real match.
        named = [
            skill("dashboard-tool", "Design", "Dashboard tooling for teams."),
            skill("alpha-tool", "Design", "Dashboard tooling for teams."),
            skill("beta-tool", "Design", "Dashboard tooling for teams."),
            skill("gamma-tool", "Design", "Dashboard tooling for teams."),
        ]
        results = rank("dashboard", named)
        self.assertTrue(results)
        self.assertEqual(results[0]["name"], "dashboard-tool")


class WorkflowTest(unittest.TestCase):
    def test_phase_assignment_rules(self):
        by_name = {s["name"]: s for s in SKILLS}
        self.assertEqual(assign_phase(by_name["user-research"]), "discover")
        self.assertEqual(assign_phase(by_name["brand-identity"]), "design")
        self.assertEqual(assign_phase(by_name["react-dashboard"]), "build")
        self.assertEqual(assign_phase(by_name["react-testing"]), "verify")
        self.assertEqual(assign_phase(by_name["deploy-pipeline"]), "ship")
        self.assertEqual(assign_phase(by_name["monitoring-ops"]), "operate")

    def test_compose_orders_phases_and_schema(self):
        composition = compose(
            "research and design then build test deploy and monitor "
            "a React dashboard",
            SKILLS,
            top=7,
            now="2026-12-12T00:00:00Z",
        )
        self.assertFalse(composition["no_match"])
        self.assertEqual(composition["generated"], "2026-12-12T00:00:00Z")
        self.assertEqual(composition["catalogue_count"], len(SKILLS))
        phase_order = [p["phase"] for p in composition["phases"]]
        self.assertEqual(
            phase_order,
            sorted(phase_order, key=PHASES.index),
        )
        for phase in composition["phases"]:
            for entry in phase["skills"]:
                for key in (
                    "name", "category", "url", "score", "evidence",
                    "inputs", "outputs",
                ):
                    self.assertIn(key, entry)
                self.assertTrue(entry["inputs"])
                self.assertTrue(entry["outputs"])

    def test_conflicts_flagged_not_dropped(self):
        dupes = [
            skill(
                "chart-design-a", "Design",
                "Design accessible charts and dashboard data visualisation "
                "with colour palettes and typography for reports.",
            ),
            skill(
                "chart-design-b", "Design",
                "Design accessible charts and dashboard data visualisation "
                "with colour palettes and typography for slides.",
            ),
        ]
        composition = compose(
            "design accessible charts dashboard visualisation", dupes, top=2
        )
        self.assertFalse(composition["no_match"])
        selected = [
            entry["name"]
            for phase in composition["phases"]
            for entry in phase["skills"]
        ]
        self.assertEqual(sorted(selected), ["chart-design-a", "chart-design-b"])
        self.assertEqual(len(composition["conflicts"]), 1)
        self.assertEqual(
            composition["conflicts"][0]["skills"],
            ["chart-design-a", "chart-design-b"],
        )

    def test_same_phase_overlap_flagged(self):
        overlapping = [
            skill(
                "chart-colours", "Design",
                "Design accessible charts with colour palettes for "
                "dashboard reports.",
            ),
            skill(
                "chart-typography", "Design",
                "Design accessible charts with typography scales for "
                "dashboard slides.",
            ),
        ]
        composition = compose(
            "design accessible charts dashboard", overlapping, top=2
        )
        self.assertFalse(composition["no_match"])
        self.assertTrue(
            any(
                "Same-phase" in conflict["reason"]
                for conflict in composition["conflicts"]
            ),
            composition["conflicts"],
        )

    def test_honest_no_match(self):
        composition = compose("zorblax quux hammock", SKILLS)
        self.assertTrue(composition["no_match"])
        self.assertEqual(composition["phases"], [])
        self.assertIn("no-match", composition["rationale"].lower())


class GenerateTest(unittest.TestCase):
    def setUp(self):
        self.composition = compose(
            "build and test a React dashboard with charts",
            SKILLS,
            top=4,
            now="2026-12-12T00:00:00Z",
        )
        self.assertFalse(self.composition["no_match"])

    def test_skill_md_frontmatter_valid(self):
        text = render_skill_md(self.composition)
        match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        self.assertIsNotNone(match)
        frontmatter, body = match.groups()
        name = re.search(r"^name: (.+)$", frontmatter, re.M).group(1)
        self.assertRegex(name, r"^composed-[a-z0-9]+(-[a-z0-9]+)*$")
        description = re.search(
            r"^description: (.+)$", frontmatter, re.M
        ).group(1)
        parsed = json.loads(description)  # YAML double-quoted scalar
        self.assertIn("React dashboard", parsed)
        self.assertIn("react-dashboard", parsed)
        self.assertTrue(body.strip())

    def test_skill_md_sections_and_provenance(self):
        text = render_skill_md(self.composition)
        for heading in (
            "## Purpose", "## Workflow", "## Conflicts & resolutions",
            "## Provenance",
        ):
            self.assertIn(heading, text)
        self.assertIn("Why selected", text)
        self.assertIn("matched terms", text)
        self.assertIn("Licence note", text)
        self.assertIn("no LLM was used", text)
        self.assertIn(
            "https://github.com/GeltraxGT/Skill-Info/tree/main/", text
        )

    def test_plan_md_checklist(self):
        text = render_plan_md(self.composition)
        self.assertIn("# Workflow plan:", text)
        self.assertIn("- [ ]", text)
        self.assertIn("## Phase:", text)

    def test_no_match_renders_honestly(self):
        composition = compose("zorblax quux", SKILLS)
        text = render_skill_md(composition)
        self.assertIn("## No match", text)
        self.assertRegex(
            text, r"(?m)^name: composed-[a-z0-9-]+$"
        )
        self.assertIn("## No match", render_plan_md(composition))

    def test_composed_name_slug(self):
        self.assertEqual(
            composed_name("Build a React Dashboard!"),
            "composed-build-react-dashboard",
        )
        self.assertEqual(composed_name("!!!"), "composed-task")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.catalogue = Path(self.tmp.name) / "catalogue.json"
        write_catalogue(SKILLS, self.catalogue)

    def test_compose_success_writes_outputs(self):
        out = Path(self.tmp.name) / "out"
        code = cli_main(
            [
                "compose", "build a React dashboard with charts",
                "--catalogue", str(self.catalogue),
                "--out", str(out),
            ]
        )
        self.assertEqual(code, 0)
        self.assertTrue((out / "SKILL.md").is_file())
        self.assertTrue((out / "plan.md").is_file())
        composition = json.loads(
            (out / "composition.json").read_text(encoding="utf-8")
        )
        self.assertFalse(composition["no_match"])

    def test_compose_no_match_exit_2(self):
        code = cli_main(
            [
                "compose", "zorblax quux hammock",
                "--catalogue", str(self.catalogue),
            ]
        )
        self.assertEqual(code, 2)

    def test_compose_missing_catalogue_exit_1(self):
        code = cli_main(
            [
                "compose", "build a dashboard",
                "--catalogue", str(Path(self.tmp.name) / "missing.json"),
            ]
        )
        self.assertEqual(code, 1)

    def test_compose_bad_top_exit_1(self):
        code = cli_main(
            [
                "compose", "build a dashboard",
                "--catalogue", str(self.catalogue), "--top", "0",
            ]
        )
        self.assertEqual(code, 1)

    def test_catalogue_command_from_local_know(self):
        know = Path(self.tmp.name) / "know.md"
        know.write_text(KNOW_FIXTURE, encoding="utf-8")
        out = Path(self.tmp.name) / "built.json"
        code = cli_main(["catalogue", "--know", str(know), "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertEqual(len(load_catalogue(out)), 3)

    def test_catalogue_command_missing_file_exit_1(self):
        code = cli_main(
            [
                "catalogue",
                "--know", str(Path(self.tmp.name) / "missing.md"),
                "--out", str(Path(self.tmp.name) / "built.json"),
            ]
        )
        self.assertEqual(code, 1)

    def test_no_subcommand_exit_1(self):
        self.assertEqual(cli_main([]), 1)


if __name__ == "__main__":
    unittest.main()
