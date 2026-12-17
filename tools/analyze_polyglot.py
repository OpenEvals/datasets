#!/usr/bin/env python3
"""Generate a Markdown summary of a validated Polyglot comparison file."""

import argparse
from collections import Counter, defaultdict
from html import escape
import json
import sys
from pathlib import Path

try:
    from .validate_polyglot import CRITERIA, PREFERENCES, validate
except ImportError:  # Running directly as a script.
    from validate_polyglot import CRITERIA, PREFERENCES, validate


def summarize(data):
    """Calculate response-level and comparison-level counts from validated data."""
    comparisons = data["comparisons"]
    languages = Counter()
    preferences = Counter()
    ratings = {criterion: Counter() for criterion in CRITERIA}
    models = defaultdict(Counter)
    identical_net_scores = 0

    for comparison in comparisons:
        languages[comparison["language"]] += 1
        preference = comparison["preference"]
        preferences[preference] += 1
        scores = []
        for position in ("a", "b"):
            response = comparison["responses"][position]
            model = models[response["model"]]
            model["responses"] += 1
            if preference in ("a", "b"):
                model["decisive"] += 1
                if preference == position:
                    model["wins"] += 1
            score = 0
            for criterion in CRITERIA:
                rating = response["ratings"][criterion]
                ratings[criterion][rating if rating is not None else "missing"] += 1
                score += (rating == "yes") - (rating == "no")
            scores.append(score)
        if preference in ("a", "b") and scores[0] == scores[1]:
            identical_net_scores += 1

    return {
        "synthetic": data["synthetic"],
        "comparisons": len(comparisons),
        "unique_prompts": len({item["prompt"] for item in comparisons}),
        "languages": languages,
        "preferences": preferences,
        "ratings": ratings,
        "models": models,
        "identical_net_scores": identical_net_scores,
    }


def cell(value):
    """Keep input-provided names inside a single Markdown table cell."""
    return escape(str(value), quote=False).replace("|", "&#124;").replace("\r", " ").replace("\n", " ")


def percent(numerator, denominator):
    return f"{100 * numerator / denominator:.1f}%" if denominator else "N/A"


def render(summary):
    lines = [
        "# Polyglot comparison analysis",
        "",
        ("**SYNTHETIC DATA:** These results are illustrative, not real evaluation results."
         if summary["synthetic"] else
         "**Non-synthetic input:** The input is marked non-synthetic; authorization and provenance are not verified."),
        "",
        "Results are descriptive, not a model leaderboard. Language, prompt, opponent and sample "
        "differences can affect comparisons.",
        "",
        "## Overview",
        "",
        f"- Comparisons: {summary['comparisons']}",
        f"- Responses: {2 * summary['comparisons']}",
        f"- Unique prompts (exact text): {summary['unique_prompts']}",
        f"- Languages: {len(summary['languages'])}",
        f"- Models: {len(summary['models'])}",
        "",
        "## Language coverage",
        "",
        "| Language | Comparisons |",
        "| --- | ---: |",
    ]
    for language, count in sorted(summary["languages"].items(), key=lambda item: (-item[1], item[0])):
        lines.append(f"| {cell(language)} | {count} |")
    lines.extend(["", "## Preferences", "", "| Preference | Comparisons |", "| --- | ---: |"])
    for preference in PREFERENCES:
        lines.append(f"| {preference} | {summary['preferences'][preference]} |")

    decisive = summary["preferences"]["a"] + summary["preferences"]["b"]
    lines.extend([
        "",
        f"Preferred response selected: {decisive}/{summary['comparisons']} "
        f"({percent(decisive, summary['comparisons'])}).",
        "",
        "## Criterion ratings",
        "",
        "| Criterion | Yes | No | Unsure | Unrecorded | Yes rate |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ])
    for criterion, counts in summary["ratings"].items():
        recorded = sum(counts[rating] for rating in ("yes", "no", "unsure"))
        lines.append(
            f"| {criterion} | {counts['yes']} | {counts['no']} | {counts['unsure']} "
            f"| {counts['missing']} | {percent(counts['yes'], recorded)} |"
        )
    lines.extend([
        "",
        "Yes rates use recorded ratings, including unsure, as the denominator; unrecorded ratings are excluded.",
        "Net scores count yes as +1 and no as -1; unsure and unrecorded ratings contribute 0. "
        "Scores may use different recorded criteria.",
        f"Preferred comparisons with identical net scores: {summary['identical_net_scores']}/{decisive} "
        f"({percent(summary['identical_net_scores'], decisive)}).",
        "",
        "## Model comparisons",
        "",
        "| Model | Responses | Decisive wins | Decisive appearances | Win rate |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for name, counts in sorted(summary["models"].items()):
        lines.append(
            f"| {cell(name)} | {counts['responses']} | {counts['wins']} "
            f"| {counts['decisive']} | {percent(counts['wins'], counts['decisive'])} |"
        )
    lines.extend([
        "",
        "Win rates are wins divided by response appearances in comparisons where A or B was preferred; "
        "both-good and both-bad comparisons are excluded. When the same model appears on both sides, "
        "both response appearances count.",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="JSON comparison file")
    args = parser.parse_args()
    try:
        with args.path.open(encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"{args.path}: {exc}", file=sys.stderr)
        return 1
    errors = validate(data)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(render(summarize(data)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
