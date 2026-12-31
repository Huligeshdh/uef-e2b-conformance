"""UEF Python SDK — E2B sandbox security conformance.

    from uef import UEF

    uef = UEF(api_key="...")
    report = await uef.run(["C01", "C02", "C03", "C04", "C05", "C06"])
    print(report.verdict)

The SDK wraps the same contract engine as the ``uef-conformance`` CLI.
"""
from .client import UEF, list_contracts
from .errors import UEFConfigError, UEFError, UEFProviderError
from .report import Observation, Report, Result, overall_verdict

__version__ = "0.2.0"

__all__ = [
    "UEF",
    "Report",
    "Result",
    "Observation",
    "overall_verdict",
    "list_contracts",
    "UEFError",
    "UEFConfigError",
    "UEFProviderError",
    "__version__",
]
