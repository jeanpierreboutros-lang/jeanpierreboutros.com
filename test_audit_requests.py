"""Production-audit safety regressions; all requests and waits are simulated."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

import audit_domain_migration
import audit_live
import audit_requests


class AuditRequestSafety(unittest.TestCase):
    def test_requests_are_sequential_with_a_gap_after_completion(self):
        now, starts, active = [0.0], [], [0]

        def wait(seconds):
            self.assertEqual(active[0], 0)
            now[0] += seconds

        def worker(task):
            self.assertEqual(active[0], 0)
            active[0] += 1
            starts.append(now[0])
            now[0] += 0.25
            active[0] -= 1
            return {"status": 200, "curl_exit": 0}

        with patch.object(audit_requests.time, "sleep", side_effect=wait):
            results, info = audit_requests.run_requests([1, 2, 3], worker)
        self.assertEqual(starts, [0.0, 3.25, 6.5])
        self.assertEqual(len(results), 3)
        self.assertTrue(info["complete"])

    def test_budget_caps_requests_and_labels_coverage_incomplete(self):
        with patch.object(audit_requests.time, "sleep"), \
             patch.object(audit_live, "fetch", return_value={"status": 200, "curl_exit": 0}) as worker:
            results, info = audit_requests.run_requests([1, 2, 3], worker, max_requests=2)
        self.assertEqual(worker.call_count, 2)
        self.assertEqual(len(results), 2)
        self.assertFalse(info["complete"])
        self.assertEqual(info["planned_requests"], 3)
        self.assertEqual(info["stop_reason"], "request budget reached")

    def test_access_and_rate_errors_stop_before_another_request(self):
        for status in (403, 429, 503):
            with self.subTest(status=status), patch.object(audit_requests.time, "sleep") as wait:
                with patch.object(audit_live, "fetch", return_value={"status": status, "curl_exit": 0}) as worker:
                    results, info = audit_requests.run_requests([1, 2, 3], worker)
                self.assertEqual(worker.call_count, 1)
                wait.assert_not_called()
                self.assertEqual(len(results), 1)
                self.assertFalse(info["complete"])
                self.assertIn(str(status), info["stop_reason"])

    def test_transport_failure_keeps_evidence_and_stops(self):
        failure = {"status": 0, "curl_exit": 28, "error": "connection timed out"}
        with patch.object(audit_live, "fetch", return_value=failure) as worker:
            results, info = audit_requests.run_requests([1, 2], worker)
        self.assertEqual(results, [failure])
        self.assertEqual(worker.call_count, 1)
        self.assertFalse(info["complete"])

    def test_expected_404_does_not_prevent_other_checks(self):
        with patch.object(audit_requests.time, "sleep"), \
             patch.object(audit_live, "fetch", side_effect=[{"status": 404}, {"status": 200}]) as worker:
            _, info = audit_requests.run_requests([1, 2], worker)
        self.assertEqual(worker.call_count, 2)
        self.assertTrue(info["complete"])

    def test_invalid_limits_fail_before_networking(self):
        for interval in (0, -1, 2.9, float("inf"), float("nan")):
            with self.subTest(interval=interval), patch.object(audit_live, "fetch") as worker:
                with self.assertRaises(argparse.ArgumentTypeError):
                    audit_requests.run_requests([1], worker, min_interval=interval)
                worker.assert_not_called()
        with self.assertRaises(argparse.ArgumentTypeError):
            audit_requests.run_requests([1], lambda task: None, max_requests=0)

    @staticmethod
    def successful_fetch(task):
        url, _, _ = task
        destination = audit_live.SITE + urlsplit(url).path
        redirects = [] if url == destination else [{"status": "HTTP/1.1 301 Moved", "location": destination}]
        return {"url": url, "status": 200, "curl_exit": 0, "effective_url": destination,
                "redirects": redirects, "matches_local_bytes": True}

    def test_both_audit_commands_preserve_partial_report_and_exit_nonzero(self):
        for module in (audit_live, audit_domain_migration):
            with self.subTest(command=module.__name__), tempfile.TemporaryDirectory() as temp:
                output = Path(temp) / "audit.json"
                with patch("sys.argv", [module.__name__, "--output", str(output), "--max-requests", "1"]), \
                     patch.object(module, "fetch", side_effect=self.successful_fetch) as worker, \
                     redirect_stdout(StringIO()):
                    with self.assertRaises(SystemExit) as stopped:
                        module.main()
                self.assertEqual(stopped.exception.code, 2)
                self.assertEqual(worker.call_count, 1)
                report = json.loads(output.read_text())
                self.assertFalse(report["complete"])
                self.assertEqual(report["request_budget"], 1)
                self.assertEqual(len(report["results"]), 1)
                self.assertGreater(report["planned_requests"], 1)

    def test_selected_url_does_not_expand_into_bot_or_matrix_variants(self):
        for module in (audit_live, audit_domain_migration):
            with self.subTest(command=module.__name__), tempfile.TemporaryDirectory() as temp:
                output = Path(temp) / "audit.json"
                url = audit_live.SITE + "/"
                with patch("sys.argv", [module.__name__, "--output", str(output), "--url", url, "--url", url]), \
                     patch.object(module, "fetch", side_effect=self.successful_fetch) as worker, \
                     redirect_stdout(StringIO()):
                    module.main()
                self.assertEqual(worker.call_count, 1)
                self.assertEqual(worker.call_args.args[0][0], url)
                report = json.loads(output.read_text())
                self.assertTrue(report["complete"])
                self.assertEqual(report["planned_requests"], 1)
                self.assertEqual(len(report["results"]), 1)

    def test_unknown_selected_url_stops_before_networking(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("sys.argv", ["audit_live", "--output", str(Path(temp) / "audit.json"),
                                    "--url", "https://example.org/"]), \
                 patch.object(audit_live, "fetch") as worker, \
                 patch("sys.stderr", new=StringIO()):
                with self.assertRaises(SystemExit):
                    audit_live.main()
            worker.assert_not_called()


if __name__ == "__main__":
    unittest.main()
