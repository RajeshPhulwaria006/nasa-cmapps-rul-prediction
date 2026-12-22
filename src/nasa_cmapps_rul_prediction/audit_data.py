"""Audit NASA C-MAPSS FD001 files and generate reports/data_audit.md.

Run from the repository root:
    python -m nasa_cmapps_rul_prediction.data_audit

Uses only the Python standard library. Looks in src/data/, src/data/CMAPSSData/,
and src/data/CMAPSSData.zip.
"""
from __future__ import annotations

import argparse
import math
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "src" / "data" / "raw"
DEFAULT_REPORT = ROOT / "docs" / "data_audit.md"
EXPECTED = {
    "train_rows": 20631, "test_rows": 13096, "train_engines": 100,
    "test_engines": 100, "rul_labels": 100, "columns": 26
}


def read_lines(filename: str) -> tuple[list[str] | None, str]:
    """Read a dataset from an extracted location or the existing ZIP archive."""
    for path in (DATA_DIR / filename, DATA_DIR / "CMAPSSData" / filename):
        if path.is_file():
            return path.read_text(encoding="utf-8").splitlines(), str(path.relative_to(ROOT))
    archive = DATA_DIR / "CMAPSSData.zip"
    if archive.is_file():
        with zipfile.ZipFile(archive) as zf:
            matches = [n for n in zf.namelist() if Path(n).name == filename]
            if matches:
                member = next((n for n in matches if "/" not in n.strip("/")), matches[0])
                return zf.read(member).decode("utf-8").splitlines(), f"{archive.relative_to(ROOT)}::{member}"
    return None, f"not found: {filename}"


def parse_rows(lines: list[str]) -> tuple[list[list[float]], list[str]]:
    rows: list[list[float]] = []
    issues: list[str] = []
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            rows.append([float(token) for token in line.split()])
        except ValueError:
            issues.append(f"Line {line_no} contains a non-numeric value.")
    return rows, issues


def audit_table(filename: str, kind: str) -> dict | None:
    lines, source = read_lines(filename)
    if lines is None:
        return None
    
    rows, issues = parse_rows(lines)
    widths = Counter(len(row) for row in rows)

    ragged = sum(n for width, n in widths.items() if width != EXPECTED["columns"])
    nonfinite = sum(not math.isfinite(v) for row in rows for v in row)
    duplicates = len(rows) - len({tuple(row) for row in rows})
    cycles: dict[int, list[float]] = defaultdict(list)
    
    for row in rows:
        if len(row) < 2 or not math.isfinite(row[0]) or not math.isfinite(row[1]):
            continue
        if not row[0].is_integer():
            issues.append(f"Non-integer engine ID encountered: {row[0]}.")
            continue
        cycles[int(row[0])].append(row[1])
    
    order_violations = sum(any(b < a for a, b in zip(seq, seq[1:])) for seq in cycles.values())
    duplicate_cycles = sum(len(seq) != len(set(seq)) for seq in cycles.values())
    
    return {
        "name": filename, "source": source, "rows": rows, "row_count": len(rows),
        "columns": len(rows[0]) if rows else 0, "ragged": ragged, "nonfinite": nonfinite,
        "duplicates": duplicates, "engines": len(cycles), "order_violations": order_violations,
        "duplicate_cycles": duplicate_cycles, "cycles": cycles, "issues": issues, "kind": kind,
    }


def load_labels() -> tuple[list[float] | None, str, list[str]]:
    lines, source = read_lines("RUL_FD001.txt")
    if lines is None:
        return None, source, ["Official RUL label file was not found."]
    
    labels: list[float] = []
    issues: list[str] = []
    
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
    
        tokens = line.split()
        if len(tokens) != 1:
            issues.append(f"RUL line {line_no} has {len(tokens)} values; expected one.")
            continue
        try:
            labels.append(float(tokens[0]))
        except ValueError:
            issues.append(f"RUL line {line_no} is not numeric.")
    
    if any(not math.isfinite(v) for v in labels):
        issues.append("One or more RUL labels are NaN or infinite.")
    
    return labels, source, issues


def status(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def run_audit(report_path: Path = DEFAULT_REPORT) -> tuple[bool, Path]:
    train = audit_table("train_FD001.txt", "train")
    test = audit_table("test_FD001.txt", "test")
    labels, labels_source, label_issues = load_labels()
    checks: list[tuple[str, str, str]] = []

    for table in (train, test):
        if table is None:
            continue
    
        name = table["name"]
        checks += [
            (f"{name}: 26-column shape", status(table["columns"] == 26 and table["ragged"] == 0), 
             f"first-row width={table['columns']}; malformed-width rows={table['ragged']}"),
            (f"{name}: numeric/finite data", status(not table["issues"] and table["nonfinite"] == 0),
             f"non-finite values={table['nonfinite']}; parse/structure issues={len(table['issues'])}"),
            (f"{name}: duplicate rows", status(table["duplicates"] == 0), f"duplicates={table['duplicates']}"),
            (f"{name}: cycle order", status(table["order_violations"] == 0),
             f"engines with decreasing cycles={table['order_violations']}"),
            (f"{name}: unique engine-cycle pairs", status(table["duplicate_cycles"] == 0),
             f"engines with repeated cycles={table['duplicate_cycles']}"),
        ]
    if train is None:
        checks.append(("Training file available", "FAIL", "train_FD001.txt not found in supported locations"))
    else:
        checks += [("Training row count", status(train["row_count"] == EXPECTED["train_rows"]),
                    f"observed={train['row_count']}; expected={EXPECTED['train_rows']}"),
                   ("Training engine count", status(train["engines"] == EXPECTED["train_engines"]),
                    f"observed={train['engines']}; expected={EXPECTED['train_engines']}")]

    if test is None:
        checks.append(("Test file available", "FAIL", "test_FD001.txt not found in supported locations"))
    else:
        checks += [("Test row count", status(test["row_count"] == EXPECTED["test_rows"]),
                    f"observed={test['row_count']}; expected={EXPECTED['test_rows']}"),
                   ("Test engine count", status(test["engines"] == EXPECTED["test_engines"]),
                    f"observed={test['engines']}; expected={EXPECTED['test_engines']}")]

    if labels is None:
        checks.append(("Official RUL labels available", "FAIL", labels_source))
    else:
        checks += [("RUL label count", status(len(labels) == EXPECTED["rul_labels"]),
                    f"observed={len(labels)}; expected={EXPECTED['rul_labels']}"),
                   ("RUL labels finite/valid", status(not label_issues and all(math.isfinite(v) for v in labels)),
                    f"issues={len(label_issues)}")]

    report_path.parent.mkdir(parents=True, exist_ok=True)
    out = ["# FD001 Data Audit", "", f"- **Generated:** {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}",
           "- **Scope:** FD001 train/test tables and official test RUL labels.",
           "- **Parser:** whitespace-separated numeric values; Python standard library only.",
           "- **Integrity note:** every status below is calculated from this run; expected counts are not substituted for observations.",
           "", "## Check results", "", "| Check | Status | Details |", "|---|---|---|"]
    out += [f"| {n} | **{s}** | {d.replace('|', r'\\|')} |" for n, s, d in checks]
    out += ["", "## File summaries", ""]

    for table in (train, test):
        if table is None:
            out += [f"### {('train' if table is train else 'test').title()} file", "", "File not found; no file-level checks could be run.", ""]
            continue
        out += [f"### {table['name']}", "", f"- **Source:** {table['source']}",
                f"- **Rows:** {table['row_count']}", f"- **Observed columns in first row:** {table['columns']}",
                f"- **Distinct engine IDs:** {table['engines']}", f"- **Duplicate full rows:** {table['duplicates']}",
                f"- **Non-finite numeric values:** {table['nonfinite']}", f"- **Rows with unexpected width:** {table['ragged']}",
                f"- **Engines with decreasing cycle order:** {table['order_violations']}",
                f"- **Engines with duplicate cycle values:** {table['duplicate_cycles']}"]
        if table["issues"]:
            out += ["", "**Issues observed:**", *[f"- {issue}" for issue in table["issues"]]]
        if table["kind"] == "test" and table["cycles"]:
            out += ["", "#### Maximum observed cycle per test engine", "", "| Engine ID | Maximum cycle |", "|---:|---:|"]
            out += [f"| {engine} | {max(seq):g} |" for engine, seq in sorted(table["cycles"].items())]
        out.append("")
    out += ["## Official RUL labels", "", f"- **Source:** {labels_source}",
            f"- **Parsed labels:** {len(labels) if labels is not None else 'N/A'}",
            f"- **Finite labels:** {sum(math.isfinite(v) for v in labels) if labels is not None else 'N/A'}",
            f"- **Parsing/quality issues:** {len(label_issues)}"]
    if labels_issues := label_issues:
        out += [f"- {issue}" for issue in labels_issues]
    if labels:
        out += [f"- **Minimum label:** {min(labels):g}", f"- **Maximum label:** {max(labels):g}"]
    out += ["", "## Interpretation notes", "",
            "- Each row is an observation within an engine trajectory; rows from one engine are not independent.",
            "- Each official test RUL value corresponds to a test engine's final observed cycle. Confirm file/engine ordering before joining labels to engine IDs.",
            "- Expected benchmark counts are validation targets, not hard-coded observed results.",
            "- A passing audit covers only the checks listed here; it does not guarantee suitability for every modeling task.", ""]
    report_path.write_text("\n".join(out), encoding="utf-8")
    return all(s == "PASS" for _, s, _ in checks), report_path



parser = argparse.ArgumentParser(description="Audit NASA C-MAPSS FD001 data.")
parser.add_argument("--report", type=Path, default=DEFAULT_REPORT, help="Markdown report output path")
args = parser.parse_args()
passed, report = run_audit(args.report)
print(f"Audit report written to: {report}")
print("Overall status: " + ("PASS" if passed else "FAIL — inspect the report"))
if not passed:
    raise SystemExit(1)
