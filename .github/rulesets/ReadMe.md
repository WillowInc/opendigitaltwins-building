# Repository rulesets

Rulesets are configured on GitHub, not in this repo. The JSON here is a checked-in copy of
what is (or should be) applied, so the configuration is reviewable and re-importable.

## `main.json`

Requires the `Validate DTDL` status check — produced by
[`.github/workflows/validate_dtdl.yml`](../workflows/validate_dtdl.yml) — to pass before a pull
request can be merged into the default branch. Organization admins can bypass it; nobody else can.

## How the automated publish PR gets through

[`merge_dtdl.yml`](../workflows/merge_dtdl.yml) opens (or updates) the `auto/ontology-republish`
PR with `GITHUB_TOKEN`, so the PR's author is `github-actions[bot]`. In this repo GitHub does
create a `pull_request` run of `Validate DTDL` for that PR, but holds it as **action required**
until a maintainer approves it (observed on the publish PRs in December 2026), so on its own the
PR waits for a person.

To avoid that, `merge_dtdl.yml` starts `validate_dtdl.yml` itself with `workflow_dispatch` on the
PR branch; dispatched runs are not held for approval. Checks from a `workflow_dispatch` run do not
count toward a ruleset's required checks ([GitHub docs: troubleshooting required status
checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)),
so when that run passes, `merge_dtdl.yml` reports a
`Validate DTDL` **commit status** on the PR's head commit, linked to the run. Commit statuses
created with `GITHUB_TOKEN` (attributed to GitHub Actions) do satisfy the ruleset. The workflow
then merges the PR. If validation fails, no status is reported, the Merge DTDL run fails, and the
PR stays open.

No bypass for the bot is needed, and none should be added, so every publish PR is validated
before it merges.

## Applying it

Import `main.json` through the UI — **Settings → Rules → Rulesets → New ruleset → Import a
ruleset** — or `POST` it:

```powershell
gh api -X POST repos/WillowInc/opendigitaltwins-building/rulesets --input .github/rulesets/main.json
```

To update the existing ruleset instead of creating a second one, `PUT` it by id:

```powershell
gh api repos/WillowInc/opendigitaltwins-building/rulesets --jq '.[] | "\(.id) \(.name)"'
gh api -X PUT repos/WillowInc/opendigitaltwins-building/rulesets/<id> --input .github/rulesets/main.json
```

`validate_dtdl.yml` must keep its `workflow_dispatch` trigger and its job name `Validate DTDL`,
or the automated publish PR will stop merging.

## Classic branch protection

Rulesets and classic branch protection are enforced together, and the most restrictive wins.
If **Settings → Branches** still has a protection rule on `main`, remove or reconcile it, or the
publish PRs will be blocked regardless of what is configured here.
