# Health check scripts

A small collection of Python scripts that does the following:
health checks, resource monitoring, incident, triage and network troubleshooting. These scripts can be run by cronjobs and results can be post to a dashboard. 

## Requirements

- Python 3.10 or newer
- Linux for the memory monitor (cgroups v2 for container memory monitoring)
- No third-party Python dependencies

## Scripts

| Script | Purpose |
| --- | --- |
| `health_check.py` | Check HTTP status and response time with retries and exponential backoff. |
| `disk_monitor.py` | Report disk usage and alert above a threshold. |
| `memory_monitor.py` | Check Linux host memory or a cgroups v2 directory's memory usage. |
| `log_analyzer.py` | Count log severity levels and flag excessive errors. |
| `tcp_check.py` | Test connectivity to a known host and TCP port. |

## Usage

Run from the repository root. Replace URLs, hosts and cgroup paths with your
own authorised targets.

```bash
python3 scripts/health_check.py http://localhost:8000 --retries 2
python3 scripts/disk_monitor.py / --threshold 85
python3 scripts/memory_monitor.py --threshold 85
python3 scripts/memory_monitor.py --cgroup /sys/fs/cgroup --threshold 90
python3 scripts/log_analyzer.py examples/application.log --error-threshold 2
python3 scripts/tcp_check.py localhost 8000 --timeout 3
```

For a local HTTP and TCP demo, open a second terminal and run:

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory examples
```

Each check returns exit code 0 for a healthy result and 1 for a detected
problem. Where applicable, exit code 2 indicates an invalid check or missing
information. 

## Tests and CI

```bash
python3 -m unittest discover -v
```

# healthcheck
