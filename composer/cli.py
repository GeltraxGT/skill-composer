"""Command line interface.

    composer compose "<task>" [--catalogue data/catalogue.json] [--top N]
                              [--out DIR] [--json]
    composer catalogue [--know PATH|URL] [--out data/catalogue.json]

Exit codes: 0 success, 2 honest no-match, 1 error (including bad usage).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .catalogue import (
    DEFAULT_CATALOGUE_PATH,
    DEFAULT_KNOW_URL,
    load_catalogue,
    parse_know_md,
    read_know,
    write_catalogue,
)
from .generate import render_plan_md, render_skill_md
from .workflow import compose


class _Parser(argparse.ArgumentParser):
    """argparse exits 2 on usage errors; the contract reserves 2 for
    honest no-match, so usage errors exit 1 here."""

    def error(self, message: str) -> None:  # noqa: D102
        self.print_usage(sys.stderr)
        print(f"{self.prog}: error: {message}", file=sys.stderr)
        raise SystemExit(1)


def _build_parser() -> argparse.ArgumentParser:
    parser = _Parser(
        prog="composer",
        description=(
            "Compose a new skill from the Skill-Info catalogue "
            "(retrieval + template composition, no LLM)."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", parser_class=_Parser)

    compose_parser = subparsers.add_parser(
        "compose", help="compose a workflow + SKILL.md for a task"
    )
    compose_parser.add_argument("task", help="task description")
    compose_parser.add_argument(
        "--catalogue", default=DEFAULT_CATALOGUE_PATH,
        help="catalogue JSON path (default: %(default)s)",
    )
    compose_parser.add_argument(
        "--top", type=int, default=8,
        help="maximum skills to select (default: %(default)s)",
    )
    compose_parser.add_argument(
        "--out", default=None,
        help="directory to write SKILL.md, plan.md, composition.json",
    )
    compose_parser.add_argument(
        "--json", action="store_true",
        help="print the composition JSON to stdout",
    )

    catalogue_parser = subparsers.add_parser(
        "catalogue", help="build the catalogue JSON from know.md"
    )
    catalogue_parser.add_argument(
        "--know", default=DEFAULT_KNOW_URL,
        help="know.md path or URL (default: Skill-Info raw GitHub URL)",
    )
    catalogue_parser.add_argument(
        "--out", default=DEFAULT_CATALOGUE_PATH,
        help="output catalogue JSON path (default: %(default)s)",
    )
    return parser


def _cmd_compose(args: argparse.Namespace) -> int:
    if not args.task.strip():
        print("error: task must not be empty", file=sys.stderr)
        return 1
    if args.top < 1:
        print("error: --top must be at least 1", file=sys.stderr)
        return 1
    try:
        skills = load_catalogue(args.catalogue)
    except (OSError, ValueError) as exc:
        print(f"error: cannot load catalogue: {exc}", file=sys.stderr)
        return 1

    composition = compose(args.task, skills, top=args.top)

    if composition["no_match"]:
        if args.json:
            print(json.dumps(composition, indent=2, ensure_ascii=False))
        else:
            print(f"No match: {composition['rationale']}")
        return 2

    if args.out:
        out_dir = Path(args.out)
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "SKILL.md").write_text(
                render_skill_md(composition), encoding="utf-8"
            )
            (out_dir / "plan.md").write_text(
                render_plan_md(composition), encoding="utf-8"
            )
            (out_dir / "composition.json").write_text(
                json.dumps(composition, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        except OSError as exc:
            print(f"error: cannot write output: {exc}", file=sys.stderr)
            return 1

    if args.json:
        print(json.dumps(composition, indent=2, ensure_ascii=False))
        if args.out:
            print(f"wrote SKILL.md, plan.md, composition.json to {args.out}",
                  file=sys.stderr)
        return 0

    print(f"Task: {composition['task']}")
    print(composition["rationale"])
    for phase in composition["phases"]:
        print(f"\n{phase['phase']}:")
        for skill in phase["skills"]:
            terms = ", ".join(skill["evidence"]["terms"])
            print(
                f"  - {skill['name']} ({skill['category']}, "
                f"score {skill['score']:.3f}; matched: {terms})"
            )
    if composition["conflicts"]:
        print("\nConflicts (flagged, not dropped):")
        for conflict in composition["conflicts"]:
            print(f"  - {' + '.join(conflict['skills'])}: {conflict['reason']}")
    if args.out:
        print(f"\nWrote SKILL.md, plan.md, composition.json to {args.out}")
    return 0


def _cmd_catalogue(args: argparse.Namespace) -> int:
    try:
        skills = parse_know_md(read_know(args.know))
        if not skills:
            print(f"error: no skills parsed from {args.know}", file=sys.stderr)
            return 1
        write_catalogue(skills, args.out)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(skills)} skills to {args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "compose":
        return _cmd_compose(args)
    if args.command == "catalogue":
        return _cmd_catalogue(args)
    parser.print_usage(sys.stderr)
    print("composer: error: a subcommand is required (compose|catalogue)",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
