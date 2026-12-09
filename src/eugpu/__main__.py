"""Command line: python -m eugpu {build,check}."""

from __future__ import annotations

import argparse
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eugpu",
        description="EU GPU access: build the routes table and calendar, check source pages.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="render the README table and the cut-off calendar")
    build.add_argument("--check", action="store_true", help="exit non-zero if the README is out of date")

    check = sub.add_parser("check", help="compare watched pages with their saved snapshots")
    check.add_argument("--report", help="write a JSON report to this path")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "build":
        print("build: not implemented yet", file=sys.stderr)
        return 0
    if args.command == "check":
        print("check: not implemented yet", file=sys.stderr)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
