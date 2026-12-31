# GitHub Actions examples

| File | Trigger | Needs a secret? | Cost |
| --- | --- | --- | --- |
| `python-fake-mode.yml` | every push/PR | no | none |
| `typescript-fake-mode.yml` | every push/PR | no | none |
| `live-e2b.yml` | manual (`workflow_dispatch`) | `E2B_API_KEY` | small — creates real sandboxes |

Copy one into `.github/workflows/` of your repository.

Notes:

* Fake mode never calls E2B and needs no key — it is safe for every pull request.
* The live workflow is manual on purpose: a pull request must never create paid sandboxes.
* The report contains no secret values; it is still your call whether to upload it as an artifact.
