"""Read-only diagnostics for the optional Exp 1 run artifacts."""

import csv
import json

if __package__:
    from . import analysis_common as common
else:
    import analysis_common as common


MARK_SKEW_LIMIT_MS = 100
MAX_SAMPLE_GAP_S = 2.5
STALL_SECONDS = 2
MIN_INTERVALS = 4
MIN_COVERAGE = 0.8
MAX_HALF_DRIFT = 0.2
MAX_RELATIVE_IQR = 0.3
COUNTERS = ("anon_accesses_cum", "file_bytes_cum")


def progress(samples, counter, measure_s):
    intervals = []
    stalls = []
    stall_start = None
    resets = gaps = 0
    for (start, before), (end, after) in zip(samples, samples[1:]):
        elapsed = end - start
        initial, final = common.number(before.get(counter)), common.number(after.get(counter))
        if elapsed <= 0 or elapsed > MAX_SAMPLE_GAP_S or initial is None or final is None or min(initial, final) < 0:
            gaps += 1
            stall_start = None
            continue
        if final < initial:
            resets += 1
            stall_start = None
            continue
        intervals.append((start, end, (final - initial) / elapsed))
        if final != initial:
            stall_start = None
            continue
        if stall_start is None:
            stall_start = start
        if end - stall_start >= STALL_SECONDS:
            if stalls and stalls[-1][0] == stall_start:
                stalls[-1][1] = end
            else:
                stalls.append([stall_start, end])

    coverage_s = sum(end - start for start, end, _ in intervals)
    span = samples[-1][0] - samples[0][0] if samples else None
    coverage = common.divide(coverage_s, measure_s or span)
    rates = common.summary([rate for _, _, rate in intervals], quartiles=True)
    relative_iqr = common.divide(rates["iqr"], rates["median"])
    half_rates = [None, None]
    if intervals:
        midpoint = (samples[0][0] + samples[-1][0]) / 2
        parts = [[], []]
        for start, end, rate in intervals:
            if start < midpoint:
                parts[0].append((min(midpoint, end) - start, rate))
            if end > midpoint:
                parts[1].append((end - max(midpoint, start), rate))
        half_rates = [common.divide(sum(duration * rate for duration, rate in half),
                                    sum(duration for duration, _ in half)) for half in parts]
    first, second = half_rates
    drift = None
    if first is not None and second is not None:
        drift = abs(second - first) / ((first + second) / 2) if first or second else 0

    if stalls or resets:
        stability = "UNSTABLE"
    elif len(intervals) < MIN_INTERVALS or coverage is None or coverage < MIN_COVERAGE or drift is None:
        stability = "INSUFFICIENT_DATA"
    elif drift > MAX_HALF_DRIFT or (relative_iqr is not None and relative_iqr > MAX_RELATIVE_IQR):
        stability = "UNSTABLE"
    else:
        stability = "STABLE"

    return {
        "status": stability, "intervals": len(intervals), "coverage_s": coverage_s,
        "coverage_fraction": coverage, "rates_per_s": rates, "half_rates_per_s": half_rates,
        "relative_half_drift": drift, "relative_iqr": relative_iqr, "stall_intervals_s": stalls,
        "counter_resets": resets, "missing_or_invalid_intervals": gaps,
    }


def metadata_skew(meta):
    if not isinstance(meta, dict):
        raise ValueError("expected a JSON object")
    skew = common.number(meta.get("mark_skew_ms"))
    if skew is not None:
        return skew
    start = common.number(meta.get("measure_start_ts"))
    done = common.number(meta.get("prewarm_done_ts"))
    if start is not None and done is not None:
        return round((start - done) * 1000, 6)
    return None


def diagnose(run):
    run_id = run.label("run_id")
    result = {
        "input": str(run.source), "line": run.line, "run_id": run_id or None, "path": None,
        "status": "MISSING", "measure_samples": 0, "progress": {}, "errors": [],
    }
    skew = {}
    if (csv_skew := run.numeric("mark_skew_ms")) is not None:
        skew["runs.csv"] = csv_skew
    if run_id and run_id not in {".", ".."} and "/" not in run_id:
        directory = run.source.parent / "raw" / run_id
        series_path = directory / "timeseries.csv"
        result["path"] = str(series_path)
        if series_path.is_file():
            try:
                with series_path.open(newline="", encoding="utf-8-sig") as handle:
                    reader = csv.DictReader(handle)
                    if not {"elapsed_s", "phase"}.issubset(reader.fieldnames or ()):
                        raise ValueError("expected elapsed_s and phase columns")
                    rows = list(reader)
                samples = [
                    (elapsed, row) for row in rows
                    if (row.get("phase") or "").strip().casefold() == "measure"
                    and (elapsed := common.number(row.get("elapsed_s"))) is not None
                ]
                skews = [value for row in rows if (value := common.number(row.get("mark_skew_ms"))) is not None]
                if skews:
                    skew["timeseries.csv"] = max(skews, key=abs)
                result.update(status="AVAILABLE", measure_samples=len(samples), progress={
                    counter: progress(samples, counter, run.count("measure_s")) for counter in COUNTERS
                })
            except (OSError, ValueError, csv.Error) as error:
                result["status"] = "UNREADABLE"
                result["errors"].append(f"timeseries.csv: {error}")
        meta_path = directory / "meta.json"
        if meta_path.is_file():
            try:
                value = metadata_skew(json.loads(meta_path.read_text(encoding="utf-8-sig")))
                if value is not None:
                    skew["meta.json"] = value
            except (OSError, ValueError) as error:
                result["errors"].append(f"meta.json: {error}")
    max_skew = max(map(abs, skew.values()), default=None)
    result.update(mark_skew_ms=skew, max_abs_mark_skew_ms=max_skew,
                  mark_skew_anomaly=None if max_skew is None else max_skew > MARK_SKEW_LIMIT_MS)
    return result
