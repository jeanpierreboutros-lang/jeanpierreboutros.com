"""Bounded, sequential production audit requests; no network access on import."""
import argparse
import math
import time


MIN_INTERVAL = 3.0
DEFAULT_BUDGET = 25
STOP_STATUSES = {403, 429, 503}


def interval_seconds(value):
    interval = float(value)
    if not math.isfinite(interval) or interval < MIN_INTERVAL:
        raise argparse.ArgumentTypeError(f"Use at least {MIN_INTERVAL:g} seconds between audit fetches")
    return interval


def request_budget(value):
    budget = int(value)
    if budget < 1:
        raise argparse.ArgumentTypeError("Request budget must be positive")
    return budget


def add_request_arguments(parser):
    parser.add_argument("--url", action="append",
                        help="Check only this URL from the audit plan; repeat for a small affected set")
    parser.add_argument("--min-interval", type=interval_seconds, default=MIN_INTERVAL,
                        help="Seconds after each completed fetch; minimum/default: 3")
    parser.add_argument("--max-requests", type=request_budget, default=DEFAULT_BUDGET,
                        help="Maximum URL fetches in this run; default: 25. Larger audits must be explicitly budgeted.")


def select_tasks(parser, tasks, urls, url_for_task):
    if not urls:
        return tasks
    by_url = {}
    for task in tasks:
        by_url.setdefault(url_for_task(task), task)
    missing = set(urls) - by_url.keys()
    if missing:
        parser.error("Requested URL is outside the audit plan: " + ", ".join(sorted(missing)))
    # First occurrence uses the ordinary audit agent; avoid expanding one
    # selected page into every bot-agent variant or duplicate matrix case.
    return [by_url[url] for url in dict.fromkeys(urls)]


def run_requests(tasks, worker, *, min_interval=MIN_INTERVAL, max_requests=DEFAULT_BUDGET):
    """Fetch one URL at a time; preserve partial results and stop on access trouble.

    A fetch can include redirect hops, so this is a URL-fetch budget rather than
    a count of every HTTP transaction. Three seconds is a conservative local
    default, not a provider-confirmed safe threshold or an availability guarantee.
    """
    interval = interval_seconds(min_interval)
    budget = request_budget(max_requests)
    results = []
    stopped = None
    for task in tasks:
        if len(results) >= budget:
            stopped = "request budget reached"
            break
        if results:
            time.sleep(interval)
        result = worker(task)
        results.append(result)
        if result.get("curl_exit") or not result.get("status"):
            stopped = "transport failure; stop and review connectivity before further requests"
            break
        if result["status"] in STOP_STATUSES:
            stopped = f"HTTP {result['status']}; stop and review access/rate limits before further requests"
            break
    return results, {
        "planned_requests": len(tasks), "request_budget": budget,
        "min_interval_seconds": interval,
        "complete": stopped is None and len(results) == len(tasks),
        "stop_reason": stopped,
    }
