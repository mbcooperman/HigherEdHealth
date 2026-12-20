"""Turns SCHEMA.md into mcp_metadata.json, which mcp-sqlite shows to Claude.

    python build_mcp_metadata.py
"""
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
SCHEMA = PROJECT / "SCHEMA.md"
METADATA = PROJECT / "mcp_metadata.json"
TABLES = ("institution_year", "metrics", "scores", "flags")


def markdown_table(section, first_heading):
    """The rows of the table whose first column has this heading."""
    body = re.search(rf"^\| {first_heading} \|.*\n\|[ |-]+\|\n((?:\|.*\n?)+)", section, re.M)[1]
    return [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in body.splitlines()]


def build_metadata():
    text = SCHEMA.read_text(encoding="utf-8")
    sections = {part.split("\n", 1)[0].strip(): part.split("\n", 1)[1]
                for part in re.split(r"^## ", text, flags=re.M)[1:]}
    tables = {}
    for name in TABLES:
        section = sections[name]
        tables[name] = {"description": section.strip().split("\n\n")[0],
                        "columns": {row[0]: row[1] for row in markdown_table(section, "Column")}}
    codes = "; ".join(f"{code} = {name}" for code, name in markdown_table(sections["institution_year"], "Code"))
    tables["institution_year"]["columns"]["carnegie_institutional_classification"] += f". Codes: {codes}"
    flags = " ".join(f"{flag} ({kind}): {when}." for flag, kind, when in markdown_table(sections["flags"], "Flag"))
    tables["flags"]["columns"]["flag"] += f". {flags}"
    return {"databases": {"dashboard": {
        "title": "HigherEd Health: financial health of U.S. private nonprofit 4-year colleges",
        "description": sections["Rules for querying"].strip().replace("**", ""),
        "tables": tables}}}


if __name__ == "__main__":
    METADATA.write_text(json.dumps(build_metadata(), indent=2) + "\n", encoding="ascii")
    print(f"Wrote {METADATA}")
