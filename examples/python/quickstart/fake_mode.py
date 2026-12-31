"""Fake-mode quickstart — no E2B API key, no network, no cost.

Run:  python examples/python/quickstart/fake_mode.py
"""
import asyncio

from uef import UEF


async def main() -> None:
    uef = UEF(fake="enforced")
    report = await uef.run(["C01", "C03"])
    print("overall:", report.verdict)
    for result in report.results:
        print(f"  {result.contract_id} {result.verdict:12s} {result.title}")


if __name__ == "__main__":
    asyncio.run(main())
