#!/usr/bin/env python3
"""Inspect Pokemon text adventure campaign saves.

Read-only helper for Codex:
    list
    summary <campaign-or-title>
    resolve <campaign-or-title>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path("pokemon-campaigns")


def load_state(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def text(value: Any, default: str = "-") -> str:
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip() or default
    if isinstance(value, list):
        values = [text(item, "") for item in value]
        values = [item for item in values if item]
        return "、".join(values) if values else default
    return str(value)


def campaign_dirs() -> list[Path]:
    if not ROOT.exists():
        return []
    return sorted(path.parent for path in ROOT.glob("*/state.json"))


def badge_progress(progress: dict[str, Any]) -> str:
    earned = len(progress.get("badges") or [])
    planned = len(progress.get("badge_plan") or []) or 8
    return f"{earned}/{planned}"


def summarize(path: Path) -> dict[str, Any]:
    state_path = path / "state.json"
    state = load_state(state_path)
    trainer = state.get("trainer", {})
    progress = state.get("progress", {})
    return {
        "directory": path.name,
        "path": str(path),
        "campaign_name": text(state.get("campaign_name")),
        "language": text(state.get("language"), "zh-CN"),
        "region": text(state.get("region")),
        "trainer": text(trainer.get("name")),
        "location": text(trainer.get("current_location")),
        "badges": badge_progress(progress),
        "last_updated": text(state.get("last_updated")),
        "dashboard": str(path / "visual" / "dashboard.md"),
    }


def all_summaries() -> list[dict[str, Any]]:
    return [summarize(path) for path in campaign_dirs()]


def matches(query: str) -> list[dict[str, Any]]:
    needle = query.strip().casefold()
    if not needle:
        return []
    summaries = all_summaries()
    exact_dir = [item for item in summaries if item["directory"].casefold() == needle]
    if exact_dir:
        return exact_dir
    exact_title = [item for item in summaries if item["campaign_name"].casefold() == needle]
    if exact_title:
        return exact_title
    return [
        item
        for item in summaries
        if needle in item["directory"].casefold()
        or needle in item["campaign_name"].casefold()
    ]


def output_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect Pokemon campaign saves.")
    parser.add_argument("command", choices=("list", "summary", "resolve"))
    parser.add_argument("query", nargs="?", help="Campaign directory or campaign name")
    args = parser.parse_args()

    if args.command == "list":
        output_json(all_summaries())
        return 0

    if not args.query:
        raise SystemExit("summary/resolve requires a campaign directory or campaign name")

    found = matches(args.query)
    if args.command == "summary":
        if len(found) == 1:
            output_json(found[0])
        else:
            output_json({"matches": found, "count": len(found)})
        return 0

    if args.command == "resolve":
        if len(found) != 1:
            output_json({"status": "ambiguous" if found else "not_found", "matches": found})
            return 2
        output_json({"status": "ok", "campaign": found[0]})
        return 0

    raise SystemExit(f"unknown command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
