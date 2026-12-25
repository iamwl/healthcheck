"""Count severity levels in a plain-text application log."""

import argparse
import re
from collections import Counter

LEVEL_PATTERN = re.compile(r"\b(DEBUG|INFO|WARNING|ERROR|CRITICAL)\b")


def analyze_logs(lines):
    counts = Counter()
    for line in lines:
        match = LEVEL_PATTERN.search(line)
        if match:
            counts[match.group(1)] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logfile")
    parser.add_argument("--error-threshold", type=int, default=5)
    args = parser.parse_args()
    if args.error_threshold < 1:
        parser.error("error threshold must be at least 1")
    try:
        with open(args.logfile, encoding="utf-8", errors="replace") as logfile:
            counts = analyze_logs(logfile)
    except OSError as exc:
        print(f"ERROR: {exc}")
        return 2
    for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
        print(f"{level}: {counts[level]}")
    errors = counts["ERROR"] + counts["CRITICAL"]
    alert = errors >= args.error_threshold
    print("ALERT: Error threshold reached" if alert else "OK: Below error threshold")
    return 1 if alert else 0


if __name__ == "__main__":
    raise SystemExit(main())
