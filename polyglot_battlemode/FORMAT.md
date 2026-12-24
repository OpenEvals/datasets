# Polyglot comparison format (draft 1.0)

This is a proposed interchange format for pairwise evaluations, not a description
of the original source files. The November 2026 collection's underlying records
are not included in this repository. Confirm permission, consent, provenance and
licensing before converting or publishing any real records.

See [`examples/synthetic.json`](examples/synthetic.json) for a fictional example.
The example is not part of the November 2026 results.

## Structure

A UTF-8 JSON file contains an object with:

| Field | Type | Meaning |
| --- | --- | --- |
| `schema_version` | string | `1.0` |
| `synthetic` | boolean | Whether all records in this file are synthetic |
| `comparisons` | array | One or more comparison objects |

Each comparison has:

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | string | Non-empty identifier, unique within the file |
| `prompt` | string | Prompt shown to the models |
| `language` | string | Language category, e.g. `Spanish`; document how it was determined in the dataset card |
| `preference` | string | `a`, `b`, `both_good`, or `both_bad` |
| `responses` | object | Objects under both `a` and `b`, corresponding to the displayed positions |

Each response has a non-empty `model` identifier, non-empty `text`, and a
`ratings` object. Ratings contain the keys `accuracy`, `usefulness`,
`language_naturalness`, and `script_accuracy`. Each value is `yes`, `no`,
`unsure`, or `null` when not recorded. Missing ratings are **not** equivalent
to `unsure`. A and B identify positions, not fixed models; the two positions
need not refer to different models.

Extra fields are permitted for future metadata. Document their meaning, any
redactions, rating rubric, model versions, language classification, and
collection methodology in the dataset card. This format does not establish
that data is safe or authorized to publish.

## Validate

From the repository root, using Python 3:

```bash
python3 tools/validate_polyglot.py polyglot_battlemode/examples/synthetic.json
python3 -m unittest discover -s tests
```

The validator checks the structure and values above; it cannot verify the
truthfulness of `synthetic`, the content's quality, consent, or license.

## Generate an analysis

The analysis tool validates the file first and writes a Markdown report to
standard output. It requires only Python 3:

```bash
python3 tools/analyze_polyglot.py polyglot_battlemode/examples/synthetic.json
```

To save a report, redirect output to a new file, for example
`python3 tools/analyze_polyglot.py path/to/comparisons.json > report.md`.
Shell redirection overwrites the destination even if validation fails, so use
a new path. The report does not include prompts or response text, but model
and language names are included; review it before sharing.

The report counts unique prompts by exact text. Criterion yes rates divide by
recorded yes, no and unsure ratings, excluding nulls. Model win rates divide
wins by response appearances in decisive comparisons; ties are excluded.
If the same model appears on both sides, it has two decisive appearances and
one win. Net score comparisons use yes minus no across recorded criteria;
missing and unsure ratings contribute zero, so unequal rating coverage can
affect interpretation. Rates with zero denominators are shown as `N/A`.

Results are descriptive, not a leaderboard. The included synthetic example
demonstrates the pipeline only; it cannot reproduce or verify the published
November 2026 results. Use real records only when their access and intended use
are authorized, and verify consent, provenance, and licensing before sharing
records or derived reports.
