"""Monitor host memory on macOS/Linux and cgroups v2 on Linux."""
import argparse
import platform
from pathlib import Path


def read_host_memory(path="/proc/meminfo"):
    values = {}
    for line in Path(path).read_text().splitlines():
        key, _, value = line.partition(":")
        if key in ("MemTotal", "MemAvailable"):
            values[key] = int(value.split()[0])
    total = values["MemTotal"]
    return (total - values["MemAvailable"]) / total * 100


def read_mac_memory():
    """Return the percentage of memory used on macOS."""
    try:
        import psutil
    except ImportError as exc:
        raise RuntimeError(
            "macOS requires psutil. Install it with: python3 -m pip install psutil"
        ) from exc
    return psutil.virtual_memory().percent


def read_cgroup_memory(directory=Path("/sys/fs/cgroup")):
    """Return the percentage of memory used in a cgroups v2 hierarchy, or None if unlimited."""
    directory = Path(directory)
    current = int((directory / "memory.current").read_text().strip())
    limit = (directory / "memory.max").read_text().strip()
    if limit == "max":
        return None
    return current / int(limit) * 100


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=float, default=85)
    parser.add_argument("--cgroup", help="Path to a cgroups v2 directory (Linux only)")
    args = parser.parse_args()
    if not 0 < args.threshold <= 100:
        parser.error("threshold must be between 0 and 100")
    os_name = platform.system()
    if args.cgroup and os_name != "Linux":
        parser.error("--cgroup is only supported on Linux")
    try:
        if args.cgroup:
            percent = read_cgroup_memory(args.cgroup)
        elif os_name == "Darwin":
            percent = read_mac_memory()
        elif os_name == "Linux":
            percent = read_host_memory()
        else:
            raise RuntimeError(f"Unsupported operating system: {os_name}")
    except (OSError, ValueError, KeyError, ZeroDivisionError, RuntimeError) as exc:
        print(f"ERROR: {exc}")
        return 2
    if percent is None:
        print("UNKNOWN: No explicit memory limit for this cgroup")
        return 2
    alert = percent >= args.threshold
    print(f"{'ALERT' if alert else 'OK'}: Memory usage is {percent:.1f}%")
    return 1 if alert else 0


if __name__ == "__main__":
    raise SystemExit(main())
