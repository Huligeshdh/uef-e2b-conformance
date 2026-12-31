"""Write a JSON report and validate it against the shared schema.

Run:  python examples/python/quickstart/json_report.py
"""
from uef import UEF
from uef_conformance.report import validate_report

report = UEF(fake="enforced").run_sync(["C01", "C03"])
path = report.write("report.json")
problems = validate_report(report.to_dict())
print("written:", path)
print("schema problems:", problems or "none")
print("overall verdict:", report.verdict)
