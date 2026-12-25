import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import URLError

from scripts.disk_monitor import check_disk
from scripts.health_check import check_health
from scripts.log_analyzer import analyze_logs
from scripts.memory_monitor import read_cgroup_memory, read_host_memory
from scripts.tcp_check import check_tcp


class HealthTests(unittest.TestCase):
    @patch("scripts.health_check.urlopen")
    def test_success(self, urlopen):
        urlopen.return_value.__enter__.return_value.status = 200
        self.assertTrue(check_health("http://localhost")[0])

    @patch("scripts.health_check.urlopen", side_effect=URLError("unavailable"))
    def test_failure(self, urlopen):
        self.assertFalse(check_health("http://localhost")[0])


class DiskTests(unittest.TestCase):
    @patch("scripts.disk_monitor.shutil.disk_usage", return_value=(100, 90, 10))
    def test_threshold_exceeded(self, disk_usage):
        self.assertEqual(check_disk("/", 85), (90, True))

    @patch("scripts.disk_monitor.shutil.disk_usage", return_value=(100, 20, 80))
    def test_under_threshold(self, disk_usage):
        self.assertEqual(check_disk("/", 85), (20, False))


class LogTests(unittest.TestCase):
    def test_count_levels(self):
        counts = analyze_logs(["INFO Started", "ERROR Timeout", "ERROR Failed",
                               "CRITICAL Failure", "unrecognized"])
        self.assertEqual(counts["ERROR"], 2)
        self.assertEqual(counts["CRITICAL"], 1)
        self.assertEqual(counts["INFO"], 1)
        self.assertEqual(counts["WARNING"], 0)


class TCPTests(unittest.TestCase):
    @patch("scripts.tcp_check.socket.create_connection", return_value=MagicMock())
    def test_connection_success(self, connection):
        self.assertTrue(check_tcp("localhost", 443)[0])

    @patch("scripts.tcp_check.socket.create_connection", side_effect=TimeoutError)
    def test_connection_failure(self, connection):
        self.assertFalse(check_tcp("localhost", 443)[0])


class MemoryTests(unittest.TestCase):
    def test_host_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            meminfo = Path(directory) / "meminfo"
            meminfo.write_text("MemTotal: 1000 kB\nMemAvailable: 250 kB\n")
            self.assertEqual(read_host_memory(meminfo), 75)

    def test_cgroup_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "memory.current").write_text("750")
            (path / "memory.max").write_text("1000")
            self.assertEqual(read_cgroup_memory(path), 75)

    def test_unlimited_cgroup(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "memory.current").write_text("750")
            (path / "memory.max").write_text("max")
            self.assertIsNone(read_cgroup_memory(path))


if __name__ == "__main__":
    unittest.main()
