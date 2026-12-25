"""Check an HTTP service's availability and response time."""

import argparse
import logging
import time
from urllib.error import URLError
from urllib.request import urlopen


def check_health(url, timeout=5):
    """Return (healthy, message) for one HTTP request."""
    start = time.monotonic()
    try:
        with urlopen(url, timeout=timeout) as response:
            status = response.status
            elapsed = (time.monotonic() - start) * 1000
            return 200 <= status < 300, f"HTTP {status} in {elapsed:.0f} ms"
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        return False, f"Request failed: {exc}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args()
    if args.timeout <= 0 or args.retries < 0:
        parser.error("timeout must be positive and retries must be non-negative")

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    for attempt in range(args.retries + 1):
        healthy, message = check_health(args.url, args.timeout)
        if healthy:
            logging.info(message)
            return 0
        logging.warning("Attempt %s: %s", attempt + 1, message)
        if attempt < args.retries:
            time.sleep(min(2 ** attempt, 30))
    logging.error("Service health check failed")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
