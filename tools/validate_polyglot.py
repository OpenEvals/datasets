#!/usr/bin/env python3
"""Validate a Polyglot comparison file without third-party dependencies."""

import argparse
import json
import sys
from pathlib import Path


CRITERIA = ("accuracy", "usefulness", "language_naturalness", "script_accuracy")
RATINGS = ("yes", "no", "unsure")
PREFERENCES = ("a", "b", "both_good", "both_bad")


def validate(data):
    """Return a list of human-readable validation errors."""
    errors = []

    def text(value, location):
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{location}: expected a non-empty string")

    if not isinstance(data, dict):
        return ["$: expected an object"]
    if data.get("schema_version") != "1.0":
        errors.append("$.schema_version: expected '1.0'")
    if not isinstance(data.get("synthetic"), bool):
        errors.append("$.synthetic: expected a boolean")
    comparisons = data.get("comparisons")
    if not isinstance(comparisons, list) or not comparisons:
        errors.append("$.comparisons: expected a non-empty array")
        return errors

    seen_ids = set()
    for index, comparison in enumerate(comparisons):
        location = f"$.comparisons[{index}]"
        if not isinstance(comparison, dict):
            errors.append(f"{location}: expected an object")
            continue
        identifier = comparison.get("id")
        text(identifier, f"{location}.id")
        if isinstance(identifier, str) and identifier.strip():
            if identifier in seen_ids:
                errors.append(f"{location}.id: duplicate comparison ID {identifier!r}")
            seen_ids.add(identifier)
        for field in ("prompt", "language"):
            text(comparison.get(field), f"{location}.{field}")
        if comparison.get("preference") not in PREFERENCES:
            errors.append(f"{location}.preference: expected one of {', '.join(PREFERENCES)}")
        responses = comparison.get("responses")
        if not isinstance(responses, dict):
            errors.append(f"{location}.responses: expected an object with a and b")
            continue
        for position in ("a", "b"):
            response_location = f"{location}.responses.{position}"
            response = responses.get(position)
            if not isinstance(response, dict):
                errors.append(f"{response_location}: expected an object")
                continue
            for field in ("model", "text"):
                text(response.get(field), f"{response_location}.{field}")
            ratings = response.get("ratings")
            if not isinstance(ratings, dict):
                errors.append(f"{response_location}.ratings: expected an object")
                continue
            for criterion in CRITERIA:
                if criterion not in ratings:
                    errors.append(f"{response_location}.ratings.{criterion}: required (use null if unrecorded)")
                elif ratings[criterion] is not None and ratings[criterion] not in RATINGS:
                    errors.append(f"{response_location}.ratings.{criterion}: expected yes, no, unsure, or null")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="JSON file to validate")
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
    print(f"{args.path}: valid ({len(data['comparisons'])} comparisons)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
