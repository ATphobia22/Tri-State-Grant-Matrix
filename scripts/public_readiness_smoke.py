#!/usr/bin/env python3
"""Public-readiness smoke tests for i-CARE GODFirst Edition.

Stdlib only. Read-only GET requests against the live Pages site and the
read-only Worker API. It never posts, never sends credentials, and never
treats a listing as an eligibility determination.

Usage:
    python3 scripts/public_readiness_smoke.py
    python3 scripts/public_readiness_smoke.py --json
    python3 scripts/public_readiness_smoke.py --strict   # expected-after-push
                                                         # checks also fail
    python3 scripts/public_readiness_smoke.py --base https://example.pages.dev \
        --worker https://example.workers.dev

Exit code: 0 when every core check passes (and, with --strict, every
expected-after-push check passes too); 1 otherwise; 2 on bad arguments.

Checks labelled EXPECTED-AFTER-PUSH describe files/headers that are part of
the public-readiness change set (robots.txt, sitemap.xml, a real 404, and
CSP/HSTS response headers). Before that change set is deployed they are
expected to fail; the script reports them honestly instead of hiding them.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://tri-state-grant-matrix.pages.dev"
DEFAULT_WORKER = "https://tri-state-grants-api.atphobia22.workers.dev"
USER_AGENT = "Mozilla/5.0 (compatible; public-readiness-smoke/1.0; +read-only)"

PAGES = [
    ("/", ["i-CARE", "GODFirst"]),
    ("/dashboard", ["i-CARE", "Dashboard"]),
    ("/lighthouses", ["Lighthouses"]),
    ("/us-grant-matrix", ["United States Grant Matrix"]),
    ("/apply", ["Application Criteria"]),
]


class Result:
    def __init__(self, name, ok, detail="", expected_after_push=False):
        self.name = name
        self.ok = bool(ok)
        self.detail = detail
        self.expected_after_push = expected_after_push

    @property
    def label(self):
        if self.ok:
            return "PASS"
        return "FAIL(expected-after-push)" if self.expected_after_push else "FAIL"

    def as_dict(self):
        return {
            "name": self.name,
            "ok": self.ok,
            "detail": self.detail,
            "expected_after_push": self.expected_after_push,
        }


def fetch(url, timeout):
    """GET url; return (status, headers dict lower-cased, decoded body, wire bytes)."""
    # Retries for a transient connection drop; a final failure is reported
    # as-is. HTTP error statuses are not retried: they are the answer.
    last_exc = None
    for attempt in range(3):
        if attempt:
            time.sleep(0.5 * attempt)
        req = urllib.request.Request(
            url,
            headers={
                "Accept-Encoding": "gzip",
                "Connection": "close",
                "User-Agent": USER_AGENT,
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                headers = {k.lower(): v for k, v in resp.headers.items()}
                status = resp.status
            break
        except urllib.error.HTTPError as exc:  # 4xx/5xx still carry a body we can inspect
            raw = exc.read() or b""
            headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
            status = exc.code
            break
        except Exception as exc:  # connection reset / incomplete read / timeout
            last_exc = exc
    else:
        raise last_exc
    body = gzip.decompress(raw) if headers.get("content-encoding") == "gzip" and raw else raw
    return status, headers, body, len(raw)


def fetch_json(url, timeout):
    status, headers, body, wire = fetch(url, timeout)
    return status, headers, json.loads(body.decode("utf-8")), wire, len(body)


def check_pages(base, timeout, results):
    for path, markers in PAGES:
        name = f"page {path}"
        try:
            status, headers, body, wire = fetch(base + path, timeout)
            text = body.decode("utf-8", "replace")
            missing = [m for m in markers if m not in text]
            ok = status == 200 and not missing and "text/html" in headers.get("content-type", "")
            detail = f"status={status} wire={wire}B decoded={len(body)}B"
            if missing:
                detail += f" missing markers={missing}"
            results.append(Result(name, ok, detail))
            if path == "/":
                check_headers(headers, results)
        except Exception as exc:  # network, TLS, decode: report, do not crash the run
            results.append(Result(name, False, f"error: {exc!r}"))


def check_headers(headers, results):
    core = {
        "x-content-type-options": "nosniff",
        "referrer-policy": None,  # any value
        "cache-control": None,
    }
    for header, want in core.items():
        got = headers.get(header)
        ok = got is not None and (want is None or want in got)
        results.append(Result(f"header {header}", ok, f"value={got!r}"))
    for header in ("content-security-policy", "strict-transport-security"):
        got = headers.get(header)
        results.append(
            Result(
                f"header {header}",
                got is not None,
                f"value={got!r}",
                expected_after_push=True,
            )
        )


def check_discovery_files(base, timeout, results):
    # robots.txt must be a real text file, not the SPA/index fallback.
    try:
        status, headers, body, wire = fetch(base + "/robots.txt", timeout)
        text = body.decode("utf-8", "replace")
        ok = (
            status == 200
            and "text/plain" in headers.get("content-type", "")
            and "user-agent" in text.lower()
            and "sitemap" in text.lower()
        )
        results.append(
            Result(
                "robots.txt",
                ok,
                f"status={status} type={headers.get('content-type')!r} wire={wire}B",
                expected_after_push=True,
            )
        )
    except Exception as exc:
        results.append(Result("robots.txt", False, f"error: {exc!r}", expected_after_push=True))

    try:
        status, headers, body, wire = fetch(base + "/sitemap.xml", timeout)
        text = body.decode("utf-8", "replace")
        ok = (
            status == 200
            and "xml" in headers.get("content-type", "")
            and "<urlset" in text
            and "/dashboard" in text
            and "/us-grant-matrix" in text
        )
        results.append(
            Result(
                "sitemap.xml",
                ok,
                f"status={status} type={headers.get('content-type')!r} wire={wire}B",
                expected_after_push=True,
            )
        )
    except Exception as exc:
        results.append(Result("sitemap.xml", False, f"error: {exc!r}", expected_after_push=True))

    try:
        status, headers, body, wire = fetch(base + "/public-readiness-no-such-page-404", timeout)
        results.append(
            Result(
                "unknown path returns 404",
                status == 404,
                f"status={status} wire={wire}B",
                expected_after_push=True,
            )
        )
    except Exception as exc:
        results.append(
            Result("unknown path returns 404", False, f"error: {exc!r}", expected_after_push=True)
        )


def expect_count(results, name, actual, minimum):
    ok = isinstance(actual, int) and actual >= minimum
    results.append(Result(name, ok, f"count={actual} (need >= {minimum})"))


def check_data_indexes(base, timeout, results):
    specs = [
        (
            "data/catalog.json",
            lambda d: (
                expect_count(results, "catalog counties", len(d.get("counties") or []), 9),
                expect_count(results, "catalog programs", len(d.get("programs") or []), 100),
            ),
        ),
        (
            "data/national/manifest.json",
            lambda d: (
                expect_count(results, "national manifest states", (d.get("totals") or {}).get("states"), 52),
                expect_count(results, "national manifest shards", len(d.get("shards") or []), 150),
            ),
        ),
        (
            "data/national/states.json",
            lambda d: expect_count(results, "national states records", len(d.get("records") or []), 52),
        ),
        (
            "data/national/sources/index.json",
            lambda d: expect_count(
                results, "sources index coverage", len(d.get("coverage") or {}), 52
            ),
        ),
        (
            "data/national/sources/manifest.json",
            lambda d: expect_count(
                results, "sources manifest shards", len(d.get("shards") or {}), 53
            ),
        ),
        (
            "data/us-grant-matrix/index.json",
            lambda d: (
                expect_count(results, "us-grant-matrix states", len(d.get("states") or []), 52),
                expect_count(
                    results,
                    "us-grant-matrix records_total",
                    (d.get("totals") or {}).get("records_total"),
                    900,
                ),
            ),
        ),
        (
            "data/us-grant-matrix/federal.json",
            lambda d: expect_count(
                results, "us-grant-matrix federal records", len(d.get("records") or []), 100
            ),
        ),
        (
            "data/criteria.json",
            lambda d: expect_count(results, "criteria sections", len(d.get("sections") or []), 1),
        ),
        (
            "data/agents/index.json",
            lambda d: expect_count(
                results, "agents summary", len(d.get("agents_summary") or []), 52
            ),
        ),
    ]
    for path, validate in specs:
        try:
            status, _headers, data, wire, decoded = fetch_json(f"{base}/{path}", timeout)
            if status != 200 or not isinstance(data, dict):
                results.append(Result(f"index {path}", False, f"status={status}"))
                continue
            results.append(
                Result(f"index {path} parses", True, f"wire={wire}B decoded={decoded}B")
            )
            validate(data)
        except Exception as exc:
            results.append(Result(f"index {path} parses", False, f"error: {exc!r}"))


def check_worker(worker, timeout, results):
    try:
        status, headers, data, wire, _decoded = fetch_json(worker + "/readyz", timeout)
        ok = (
            status == 200
            and data.get("status") == "ready"
            and data.get("counties") == 9
            and isinstance(data.get("programs"), int)
            and data["programs"] >= 100
            and isinstance(data.get("warnings"), list)
        )
        results.append(
            Result(
                "worker /readyz",
                ok,
                f"status={status} wire={wire}B programs={data.get('programs')} "
                f"counties={data.get('counties')} warnings={data.get('warnings')}",
            )
        )
        results.append(
            Result(
                "worker header x-content-type-options",
                "nosniff" in headers.get("x-content-type-options", ""),
                f"value={headers.get('x-content-type-options')!r}",
            )
        )
    except Exception as exc:
        results.append(Result("worker /readyz", False, f"error: {exc!r}"))

    try:
        status, _h, data, wire, _d = fetch_json(worker + "/version", timeout)
        ok = status == 200 and bool(data.get("source_version"))
        results.append(
            Result(
                "worker /version",
                ok,
                f"status={status} wire={wire}B source_version={data.get('source_version')!r} "
                f"eligibility_verified={data.get('eligibility_verified')!r}",
            )
        )
    except Exception as exc:
        results.append(Result("worker /version", False, f"error: {exc!r}"))

    try:
        status, _h, data, wire, _d = fetch_json(worker + "/v1/usa/IN/overview", timeout)
        ok = (
            status == 200
            and data.get("state") == "IN"
            and data.get("eligibility_verified") is False
        )
        results.append(
            Result(
                "worker /v1/usa/IN/overview",
                ok,
                f"status={status} wire={wire}B state={data.get('state')!r} "
                f"eligibility_verified={data.get('eligibility_verified')!r}",
            )
        )
    except Exception as exc:
        results.append(Result("worker /v1/usa/IN/overview", False, f"error: {exc!r}"))

    try:
        status, _h, data, wire, _d = fetch_json(
            worker + "/v1/usa/IN/opportunities?limit=1", timeout
        )
        total = data.get("total")
        items = data.get("items") or data.get("opportunities") or data.get("records")
        ok = status == 200 and data.get("state") == "IN" and (
            isinstance(total, int) or isinstance(items, list)
        )
        results.append(
            Result(
                "worker /v1/usa/IN/opportunities?limit=1",
                ok,
                f"status={status} wire={wire}B total={total!r} "
                f"items={len(items) if isinstance(items, list) else None}",
            )
        )
    except Exception as exc:
        results.append(
            Result("worker /v1/usa/IN/opportunities?limit=1", False, f"error: {exc!r}")
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default=DEFAULT_BASE, help="Pages site base URL")
    parser.add_argument("--worker", default=DEFAULT_WORKER, help="Worker API base URL")
    parser.add_argument("--timeout", type=float, default=20.0, help="per-request timeout, seconds")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="also fail on expected-after-push checks (use after deploying them)",
    )
    args = parser.parse_args(argv)
    base = args.base.rstrip("/")
    worker = args.worker.rstrip("/")

    started = time.time()
    results = []
    check_pages(base, args.timeout, results)
    check_discovery_files(base, args.timeout, results)
    check_data_indexes(base, args.timeout, results)
    check_worker(worker, args.timeout, results)
    elapsed = time.time() - started

    core = [r for r in results if not r.expected_after_push]
    expected = [r for r in results if r.expected_after_push]
    core_failed = [r for r in core if not r.ok]
    expected_failed = [r for r in expected if not r.ok]
    passed = not core_failed and (not args.strict or not expected_failed)

    if args.json:
        print(
            json.dumps(
                {
                    "base": base,
                    "worker": worker,
                    "strict": args.strict,
                    "passed": passed,
                    "elapsed_seconds": round(elapsed, 2),
                    "core": {"passed": len(core) - len(core_failed), "total": len(core)},
                    "expected_after_push": {
                        "passed": len(expected) - len(expected_failed),
                        "total": len(expected),
                    },
                    "results": [r.as_dict() for r in results],
                },
                indent=2,
            )
        )
    else:
        for r in results:
            print(f"[{r.label}] {r.name} — {r.detail}")
        print(
            f"\nCore: {len(core) - len(core_failed)}/{len(core)} passed. "
            f"Expected-after-push: {len(expected) - len(expected_failed)}/{len(expected)} passed. "
            f"Elapsed: {elapsed:.1f}s. Strict: {args.strict}."
        )
        print("RESULT:", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
