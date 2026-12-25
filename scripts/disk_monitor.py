"""Check disk usage against a configurable threshold."""

import argparse
import shutil


def check_disk(path, threshold=85):
    total, used, _ = shutil.disk_usage(path)
    percent = used / total * 100
    return percent, percent >= threshold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="/")
    parser.add_argument("--threshold", type=float, default=85)
    args = parser.parse_args()
    if not 0 < args.threshold <= 100:
        parser.error("threshold must be between 0 and 100")
    try:
        percent, alert = check_disk(args.path, args.threshold)
    except OSError as exc:
        print(f"ERROR: {exc}")
        return 2
    print(f"{'ALERT' if alert else 'OK'}: {args.path} is {percent:.1f}% used")
    return 1 if alert else 0


if __name__ == "__main__":
    raise SystemExit(main())
