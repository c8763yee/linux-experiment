"""CSV, summary statistics, and report helpers shared by the analyzers."""

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


def number(value):
    try:
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                pass
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


@dataclass
class Run:
    source: Path
    line: int
    fields: dict

    def label(self, field):
        return (self.fields.get(field) or "").strip()

    def numeric(self, field):
        return number(self.fields.get(field))

    def count(self, field):
        value = self.numeric(field)
        return value if value is not None and value >= 0 else None


def read_runs(paths, required_fields):
    runs = []
    sources = []
    for path in dict.fromkeys(Path(path).resolve() for path in paths):
        source = {"path": str(path), "rows": 0, "excluded_status": 0, "excluded_oom": 0}
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            missing = set(required_fields) - set(reader.fieldnames or ())
            if missing:
                raise ValueError(f"{path}: missing grouping columns {', '.join(sorted(missing))}")
            for fields in reader:
                source["rows"] += 1
                run = Run(path, reader.line_num, fields)
                if run.label("status").casefold() not in {
                    "", "ok", "success", "successful", "pass", "passed", "complete", "completed", "done",
                }:
                    source["excluded_status"] += 1
                elif (run.count("oom_events") or 0) > 0:
                    source["excluded_oom"] += 1
                else:
                    runs.append(run)
        sources.append(source)
    return runs, sources


def group_runs(runs, strings=(), numbers=(), optional=()):
    groups = defaultdict(list)
    excluded = 0
    for run in runs:
        labels = tuple(run.label(field) for field in strings)
        values = tuple(run.count(field) for field in numbers)
        extra = tuple(run.count(field) for field in optional)
        if (not all(labels) or None in values or
                any(value is None and run.label(field).casefold() not in {"", "na", "n/a", "nan", "null"}
                    for field, value in zip(optional, extra))):
            excluded += 1
        else:
            groups[labels + values + extra].append(run)
    return groups, excluded


def group_order(key):
    return tuple((value is not None, value) for value in key)


def values(runs, field):
    return [value for run in runs if (value := run.count(field)) is not None]


def quantile(ordered, probability):
    """Linearly interpolate at position (n - 1) * p in sorted observations."""
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def summary(samples, *, quartiles=False):
    result = {"n": len(samples), "median": None, "min": None, "max": None}
    if samples:
        result.update(median=statistics.median(samples), min=min(samples), max=max(samples))
    if quartiles:
        ordered = sorted(samples)
        q1, q3 = (quantile(ordered, p) if ordered else None for p in (0.25, 0.75))
        result.update(q1=q1, q3=q3, iqr=q3 - q1 if ordered else None)
    return result


def divide(numerator, denominator):
    return numerator / denominator if numerator is not None and denominator else None


def difference(value, baseline):
    return value - baseline if value is not None and baseline is not None else None


def fmt(value):
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.6g}"
    return str(value).replace("|", "\\|").replace("\n", " ")


def percent(value, *, decimals=2):
    return "—" if value is None else f"{value:.{decimals}%}"


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    lines.extend("| " + " | ".join(map(fmt, row)) + " |" for row in rows)
    return "\n".join(lines)


def input_report(report):
    return table(
        ("Input", "Rows", "Excluded status", "Excluded OOM"),
        ([source[key] for key in ("path", "rows", "excluded_status", "excluded_oom")]
         for source in report["inputs"]),
    ) + f"\n\nRows with unusable grouping fields: {report['excluded_grouping']}."


def cli_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("runs_csv", type=Path, nargs="*", help="runs.csv inputs")
    parser.add_argument("--input", type=Path, action="append", nargs="+", default=[],
                        metavar="CSV", help="one or more runs.csv inputs (repeatable)")
    parser.add_argument("--out-md", type=Path, help="Markdown report path (default: stdout)")
    parser.add_argument("--out-json", type=Path, help="JSON report path")
    return parser


def run_cli(parser, analyze, render, argv=None, **kwargs):
    args = parser.parse_args(argv)
    paths = args.runs_csv + [path for option in args.input for path in option]
    if not paths:
        parser.error("provide at least one runs.csv input")
    inputs = {path.resolve() for path in paths}
    outputs = [path.resolve() for path in (args.out_md, args.out_json) if path is not None]
    if set(outputs) & inputs or len(set(outputs)) != len(outputs):
        parser.error("report paths must be distinct from each other and from inputs")
    try:
        report = analyze(paths, **{key: getattr(args, arg) for key, arg in kwargs.items()})
        markdown = render(report) + "\n"
        if args.out_md:
            args.out_md.write_text(markdown, encoding="utf-8")
        else:
            sys.stdout.write(markdown)
        if args.out_json:
            args.out_json.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
