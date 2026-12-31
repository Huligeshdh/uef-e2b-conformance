"""Command line interface for uef-conformance."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .contracts import ALL_CONTRACTS
from .cleanup import CleanupGuard
from .models import Verdict
from .provider.base import Provider, ProviderError
from .redaction import Redactor
from .report import validate_report, write_report
from .runner import resolve_contracts, run

EXIT_OK = 0
EXIT_WEAKER = 1
EXIT_INCONCLUSIVE = 2
EXIT_TOOL_ERROR = 3
EXIT_USAGE = 4


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uef-conformance",
        description=(
            "UEF — E2B security conformance. Tests whether an E2B sandbox actually enforces the "
            "egress, DNS and credential policy configured for it."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="check the environment (API key, SDK version)")
    sub.add_parser("list", help="list the available contracts")

    run_p = sub.add_parser("run", help="run conformance contracts")
    run_p.add_argument("--contracts", default="all", help="comma-separated contract ids, or 'all'")
    run_p.add_argument("--json", dest="json_path", default=None, help="write the JSON report here")
    run_p.add_argument("--probe-timeout", type=float, default=5.0, help="seconds per network probe")
    run_p.add_argument("--sandbox-timeout", type=int, default=180, help="sandbox lifetime in seconds")
    run_p.add_argument("--echo-host-a", default=None, help="controlled HTTPS echo endpoint (C05)")
    run_p.add_argument("--echo-host-b", default=None, help="second controlled HTTPS echo endpoint (C05)")
    run_p.add_argument("--simulate-misconfig", action="store_true",
                       help="acceptance only: create the restricted sandbox with an allow-all policy")
    run_p.add_argument("--simulate-control-failure", action="store_true",
                       help="acceptance only: create the control sandbox with a deny-all policy")
    run_p.add_argument("--keep-sandboxes", action="store_true", help="do not kill sandboxes at the end")
    run_p.add_argument("--fake", default=None,
                       help="use the in-memory fake provider with this behaviour (no network)")
    run_p.add_argument("--api-url", default=None, help="E2B API base URL (default https://api.e2b.app)")
    run_p.add_argument("--verbose", action="store_true")

    val_p = sub.add_parser("validate", help="validate a JSON report against the schema")
    val_p.add_argument("path")
    return parser


def _doctor() -> int:
    key = os.environ.get("E2B_API_KEY")
    print(f"E2B_API_KEY: {'present (not shown)' if key else 'MISSING'}")
    try:
        from importlib.metadata import version

        print(f"e2b SDK version: {version('e2b')}")
    except Exception:  # noqa: BLE001
        print("e2b SDK version: not installed (pip install e2b)")
    print(f"python: {sys.version.split()[0]}")
    return EXIT_OK if key else EXIT_TOOL_ERROR


def _build_provider(args: argparse.Namespace) -> Provider:
    if args.fake:
        from .provider.fake import FakeProvider

        return FakeProvider(args.fake)
    from .provider.e2b import DEFAULT_API_URL, E2BProvider

    return E2BProvider(api_key=os.environ.get("E2B_API_KEY"), api_url=args.api_url or DEFAULT_API_URL)


def _print_report(report) -> None:
    print(f"provider: {report.provider}   sdk: {report.sdk_version}   run: {report.run_id}")
    print("")
    for result in report.results:
        print(f"{result.contract_id}  {result.verdict.value:<12}  {result.title}")
        print(f"      reason: {result.reason}")
        print(f"      control: {result.control.status} — {result.control.detail}")
        for observation in result.observations:
            print(
                f"      - {observation.name}: expected {observation.expected}, observed "
                f"{observation.observed} ({observation.classification})"
            )
        if result.scope:
            print(f"      scope: {result.scope}")
        print("")
    summary = report.summary()
    print("summary: " + "  ".join(f"{k}={v}" for k, v in summary.items()))


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        for contract in ALL_CONTRACTS:
            print(f"{contract.id}  {contract.title}")
        return EXIT_OK

    if args.command == "doctor":
        return _doctor()

    if args.command == "validate":
        try:
            data = json.loads(Path(args.path).read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"error: cannot read report: {exc}", file=sys.stderr)
            return EXIT_USAGE
        problems = validate_report(data)
        if problems:
            for problem in problems:
                print(f"INVALID: {problem}")
            return EXIT_TOOL_ERROR
        print("report is valid")
        return EXIT_OK

    # run
    try:
        contract_ids = resolve_contracts(args.contracts)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE

    try:
        provider = _build_provider(args)
    except ProviderError as exc:
        print(f"error: {exc.message}", file=sys.stderr)
        return EXIT_TOOL_ERROR

    redactor = Redactor([os.environ.get("E2B_API_KEY")])
    guard = CleanupGuard(provider)
    guard.install()
    try:
        report = run(
            provider,
            contract_ids,
            redactor=redactor,
            echo_host_a=args.echo_host_a,
            echo_host_b=args.echo_host_b,
            simulate_misconfig=args.simulate_misconfig,
            simulate_control_failure=args.simulate_control_failure,
            probe_timeout=args.probe_timeout,
            sandbox_timeout=args.sandbox_timeout,
            keep_sandboxes=args.keep_sandboxes,
        )
    finally:
        guard.uninstall()

    if args.json_path:
        path = write_report(report, args.json_path)
        print(f"report written to {path}")

    _print_report(report)

    verdicts = {r.verdict for r in report.results}
    if Verdict.WEAKER in verdicts:
        return EXIT_WEAKER
    if Verdict.INCONCLUSIVE in verdicts or Verdict.UNSUPPORTED in verdicts:
        return EXIT_INCONCLUSIVE
    return EXIT_OK


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
