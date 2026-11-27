"""Check a labeled-image CSV manifest without opening image files."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from typing import Iterable, Mapping

REQUIRED_FIELDS = {"relative_path", "label", "split"}
DEMO_ROWS = (
    {"relative_path": "synthetic/sample-a.png", "label": "sign_a", "split": "train"},
    {"relative_path": "synthetic/sample-b.png", "label": "sign_b", "split": "train"},
    {"relative_path": "synthetic/sample-c.png", "label": "sign_a", "split": "validation"},
    {"relative_path": "synthetic/sample-d.png", "label": "sign_b", "split": "test"},
)


def audit_rows(rows: Iterable[Mapping[str, str]]) -> dict[str, object]:
    seen: dict[str, list[int]] = defaultdict(list)
    path_splits: dict[str, set[str]] = defaultdict(set)
    labels: set[str] = set()
    splits: set[str] = set()
    row_count = 0
    missing = 0
    for row_number, row in enumerate(rows, start=2):
        row_count += 1
        relative_path = (row.get("relative_path") or "").strip()
        label = (row.get("label") or "").strip()
        split = (row.get("split") or "").strip().casefold()
        if not relative_path or not label or not split:
            missing += 1
            continue
        seen[relative_path.casefold()].append(row_number)
        path_splits[relative_path.casefold()].add(split)
        labels.add(label)
        splits.add(split)
    duplicates = [row_numbers for row_numbers in seen.values() if len(row_numbers) > 1]
    leakage = [group for path, group in seen.items() if len(path_splits[path]) > 1]
    duplicate_rows = sorted({number for group in duplicates for number in group})
    leakage_rows = sorted({number for group in leakage for number in group})
    return {
        "rows": row_count,
        "labels": len(labels),
        "splits": len(splits),
        "missing_rows": missing,
        "duplicate_groups": len(duplicates),
        "duplicate_row_numbers": duplicate_rows,
        "split_leakage_groups": len(leakage),
        "split_leakage_row_numbers": leakage_rows,
    }


def audit_csv(input_path: Path) -> dict[str, object]:
    with input_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not REQUIRED_FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain relative_path, label, and split columns.")
        return audit_rows(reader)


def print_report(report: dict[str, object]) -> None:
    print(f"Rows: {report['rows']}; labels: {report['labels']}; splits: {report['splits']}")
    print(f"Rows with missing metadata: {report['missing_rows']}")
    print(f"Duplicate path groups: {report['duplicate_groups']}")
    print("Duplicate row numbers: " + (", ".join(map(str, report["duplicate_row_numbers"])) or "none"))
    print(f"Paths crossing splits: {report['split_leakage_groups']}")
    print("Split-leakage row numbers: " + (", ".join(map(str, report["split_leakage_row_numbers"])) or "none"))
    print("Image bytes are never opened or inspected.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit dataset metadata only.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="CSV manifest path")
    source.add_argument("--demo", action="store_true", help="Use the synthetic in-source manifest")
    args = parser.parse_args()
    try:
        report = audit_rows(DEMO_ROWS) if args.demo else audit_csv(args.input)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print_report(report)


if __name__ == "__main__":
    main()
