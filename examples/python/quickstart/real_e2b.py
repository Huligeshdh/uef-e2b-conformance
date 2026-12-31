"""Real E2B quickstart — needs E2B_API_KEY (creates real sandboxes; small cost).

Run:  $env:E2B_API_KEY = "..."   (PowerShell)   then   python examples/python/quickstart/real_e2b.py
C05 is skipped here because it needs two controlled HTTPS echo endpoints (see echo-endpoints/).
"""
import asyncio
import os
import sys

from uef import UEF


async def main() -> int:
    if not os.environ.get("E2B_API_KEY"):
        print("E2B_API_KEY is not set — this example needs a real key.")
        return 1
    uef = UEF()
    report = await uef.run(["C01", "C02", "C03", "C04", "C06"])
    print("overall:", report.verdict)
    for result in report.results:
        print(f"  {result.contract_id} {result.verdict:12s} {result.title}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
