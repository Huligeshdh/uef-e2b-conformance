# Contributor recruitment guide

The goal is a first contribution that is useful to the project, not activity for its own sake.

## Who to invite

People who already work on sandboxed execution, agent frameworks or security testing — they are
the ones who can judge a contract. Not cold contacts: people who have opened an issue, reported a
verdict, or written a repo that runs code in sandboxes.

## The path (a newcomer should finish it without asking the maintainer)

1. Read `README.md` → install → `uef-conformance run --fake enforced` (60 s).
2. Read `docs/CONTRIBUTORS.md` → clone → `python -m pytest -q` (5 min).
3. Pick an issue labelled **good first issue** (`launch/good-first-issues.md`).
4. Open a PR with the template filled in.
5. A maintainer reviews within a few days and says thank you in the release notes.

## What the maintainer does

- Label new issues `good first issue` only when the fix is small and the scope is clear.
- Reply to every first-time PR with what was good, not only what to change.
- Never merge a change that weakens the verdict rules (a timeout is never ENFORCED; a failed
  control is INCONCLUSIVE).
- Credit contributors in the release notes.

## Where to look for the first contributors

- People who opened an issue or reported a verdict.
- The authors of the awesome-list PRs.
- E2B community members who answered the feedback request.
- **Not**: mass invitations, DM campaigns, or follow-for-follow.

## What not to do

- Do not create artificial issues to look busy.
- Do not promise features or a roadmap you have not decided.
- Do not ask for stars.

## Definition of done for "contributor acquired"

A GitHub account other than the owner with a **merged** commit, or a merged PR that came from a
fork. Track it in `reports/global-adoption-dashboard.md`.
