#!/usr/bin/env python3
"""Select exact Linux v6.17 reclaim-path excerpts for the fixed token budget."""
import argparse
import hashlib
import json
from pathlib import Path

V617_SHA256 = "d7606c1c3015bbc542c702ef5de5c263cc96a6cbadc6c40a73f3c9cd190a2559"
RANGES = (
    (6609, 6652, "try_to_free_pages"),
    (6980, 7027, "balance_pgdat"),
    (7365, 7397, "kswapd"),
    (1094, 1168, "shrink_folio_list"),
    (6380, 6490, "do_try_to_free_pages"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("metadata", type=Path)
    args = parser.parse_args()
    source = args.source.read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    if digest != V617_SHA256:
        parser.error("the input must be unmodified upstream Linux v6.17 mm/vmscan.c")
    lines = source.decode().splitlines(keepends=True)
    parts = ["Linux 6.17 mm/vmscan.c implements memory reclaim when free pages are scarce. "
             "Direct reclaim runs in the allocating task; kswapd is a background reclaim thread. "
             "The excerpts below show entry points and parts of the folio scanning path.\n"]
    for lo, hi, name in RANGES:
        parts += [f"\n--- vmscan.c lines {lo}–{hi}: {name} ---\n", "".join(lines[lo - 1:hi])]
    passage = "".join(parts)
    args.out.write_text(passage)
    args.metadata.write_text(json.dumps({
        "source": "https://github.com/torvalds/linux/blob/v6.17/mm/vmscan.c",
        "source_sha256": digest, "source_bytes": len(source), "source_lines": len(lines),
        "candidate_excerpts": [dict(start_line=lo, end_line=hi, path=name) for lo, hi, name in RANGES],
        "passage_sha256": hashlib.sha256(passage.encode()).hexdigest(),
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
