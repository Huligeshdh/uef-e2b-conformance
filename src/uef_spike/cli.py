"""Command line interface for the UEF Validation Spike (Phase 1).

    python -m uef_spike suite
    python -m uef_spike identity new --file identity-a.json --runner-id runner-a --operator operator-a
    python -m uef_spike run --identity identity-a.json --provider fake --behaviour enforced --out a.json
    python -m uef_spike compare a.json b.json
    python -m uef_spike show a.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .compare import INCONCLUSIVE, NOT_DEMONSTRATED, REPRODUCED, compare
from .identity import RunnerIdentity
from .runner import Runner
from .suite import POLICY, SUITE, policy_hash, suite_hash, write_pinned

EXIT_OK = 0
EXIT_NOT_DEMONSTRATED = 1
EXIT_INCONCLUSIVE = 2
EXIT_USAGE = 4


def _provider(args: argparse.Namespace):
    if args.provider == "fake":
        from uef_conformance.provider.fake import FakeProvider

        return "fake", (lambda: FakeProvider(args.behaviour))
    from uef_conformance.provider.e2b import E2BProvider

    return "e2b", (lambda: E2BProvider())


def _cmd_suite(args: argparse.Namespace) -> int:
    print(json.dumps({"suite_id": SUITE["suite_id"], "suite_sha256": suite_hash(),
                      "policy_id": POLICY["policy_id"], "policy_sha256": policy_hash(),
                      "clauses": [c["id"] for c in SUITE["clauses"]]}, indent=2))
    if args.write:
        suite_path, policy_path = write_pinned(args.write)
        print(f"written: {suite_path}")
        print(f"written: {policy_path}")
    return EXIT_OK


def _cmd_identity(args: argparse.Namespace) -> int:
    identity = RunnerIdentity.generate(args.runner_id, args.operator)
    path = identity.save(args.file)
    print(f"identity written to {path}")
    print(f"runner_id: {identity.runner_id}")
    print(f"operator: {identity.operator}")
    print(f"key_id: {identity.key_id()}")
    print("keep the private key secret; the public key goes into every statement")
    return EXIT_OK


def _cmd_run(args: argparse.Namespace) -> int:
    identity = RunnerIdentity.load(args.identity)
    provider_name, factory = _provider(args)
    runner = Runner(
        identity=identity,
        provider_name=provider_name,
        provider_factory=factory,
        repeats=args.repeats,
        echo_host_a=args.echo_host_a,
        echo_host_b=args.echo_host_b,
    )
    statement = runner.run()
    out = Path(args.out)
    out.write_text(json.dumps(statement, indent=2) + "\n", encoding="utf-8")
    verdicts = {c["id"]: c["verdict"] for c in statement["clauses"]}
    print(f"statement written to {out}")
    print(f"runner: {identity.runner_id}  operator: {identity.operator}  provider: {provider_name}")
    print(f"suite_sha256: {statement['suite']['sha256']}")
    print(f"verdicts: {json.dumps(verdicts)}")
    return EXIT_OK


def _cmd_compare(args: argparse.Namespace) -> int:
    a = json.loads(Path(args.a).read_text(encoding="utf-8"))
    b = json.loads(Path(args.b).read_text(encoding="utf-8"))
    agreement = compare(a, b)
    print(f"outcome: {agreement.outcome}")
    for reason in agreement.reasons:
        print(f"  - {reason}")
    if args.json:
        Path(args.json).write_text(json.dumps(agreement.to_dict(), indent=2) + "\n", encoding="utf-8")
    if agreement.outcome == REPRODUCED:
        return EXIT_OK
    if agreement.outcome == NOT_DEMONSTRATED:
        return EXIT_NOT_DEMONSTRATED
    return EXIT_INCONCLUSIVE if agreement.outcome == INCONCLUSIVE else EXIT_USAGE


def _cmd_show(args: argparse.Namespace) -> int:
    statement = json.loads(Path(args.statement).read_text(encoding="utf-8"))
    summary = {
        "runner": statement.get("runner", {}).get("id"),
        "operator": statement.get("runner", {}).get("operator"),
        "provider": statement.get("runner", {}).get("provider"),
        "suite_sha256": statement.get("suite", {}).get("sha256"),
        "policy_sha256": statement.get("policy", {}).get("sha256"),
        "config_digest": statement.get("config_digest"),
        "oracle_lineage": statement.get("oracle", {}).get("implementation_sha256"),
        "issued_at": statement.get("issued_at"),
        "expires_at": statement.get("expires_at"),
        "verdicts": {c["id"]: c["verdict"] for c in statement.get("clauses", [])},
    }
    print(json.dumps(summary, indent=2))
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="uef-spike", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_suite = sub.add_parser("suite", help="print the pinned suite and policy hashes")
    p_suite.add_argument("--write", help="write suite.json and policy.json to this directory")
    p_suite.set_defaults(func=_cmd_suite)

    p_id = sub.add_parser("identity", help="runner identity (signing key)")
    id_sub = p_id.add_subparsers(dest="identity_command", required=True)
    p_new = id_sub.add_parser("new", help="generate a new runner identity")
    p_new.add_argument("--file", required=True)
    p_new.add_argument("--runner-id", required=True)
    p_new.add_argument("--operator", required=True)
    p_new.set_defaults(func=_cmd_identity)

    p_run = sub.add_parser("run", help="run the pinned suite and sign a statement")
    p_run.add_argument("--identity", required=True)
    p_run.add_argument("--provider", choices=["fake", "e2b"], default="fake")
    p_run.add_argument("--behaviour", default="enforced", help="fake provider behaviour")
    p_run.add_argument("--out", required=True)
    p_run.add_argument("--repeats", type=int, default=None)
    p_run.add_argument("--echo-host-a", default=None)
    p_run.add_argument("--echo-host-b", default=None)
    p_run.set_defaults(func=_cmd_run)

    p_cmp = sub.add_parser("compare", help="compare two statements")
    p_cmp.add_argument("a")
    p_cmp.add_argument("b")
    p_cmp.add_argument("--json", default=None, help="write the agreement result as JSON")
    p_cmp.set_defaults(func=_cmd_compare)

    p_show = sub.add_parser("show", help="print a statement summary")
    p_show.add_argument("statement")
    p_show.set_defaults(func=_cmd_show)
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
