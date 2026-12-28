# agent-roles

A ZCode plugin marketplace holding specialised agent-role decompositions, one plugin per
folder. The first is **`qa/`** — six complementary QA roles that run a gated pipeline where
every quality claim is backed by a command another role can re-run.

## Repository layout

| Path | Contents |
|---|---|
| [`marketplace.json`](marketplace.json) | Marketplace manifest listing the plugins |
| [`qa/`](qa/README.md) | The `qa` plugin: lead skill, five subagent roles, shared toolchain reference |
| [`fixtures/py-sample/`](fixtures/py-sample/) | Small Python/pytest target used as the QA baseline |
| [`openspec/`](openspec/) | Spec-driven change management (`add-qa-agent-roles` is the active change) |

## Plugins

### qa — QA agent roles

A lead skill (`/qa-pipeline`) orchestrates from the main session and dispatches five agents:
**qa-strategist** (risk-based test plan), **qa-test-author** (black-box test authoring),
**qa-test-reviewer** (gate reviews), **qa-explorer** (optional exploratory testing) and
**qa-triage** (failure triage). Stages write artifacts to `<target>/.qa-runs/<run-id>/` with
an append-only `log.md` and a resumable `state.json`; every gate is reviewer-accepted with a
bounded round cap. See [`qa/README.md`](qa/README.md) for the pipeline, install, usage and
configuration knobs.

### Install

1. ZCode UI → Plugin Marketplace → Add → paste this repository root (it contains
   `marketplace.json`).
2. Install the `qa` plugin and run `/qa-pipeline` on a target (try `fixtures/py-sample/`).

Manual fallback without the marketplace: copy `qa/agents/*.md` into the workspace's
`.zcode/agents/`; the lead skill can also be run manually stage by stage.

## Adding a new decomposition

Each decomposition lives in its own top-level folder with its own `README.md` and is listed
as a plugin in `marketplace.json`. Shared rules are never duplicated across roles — they live
in exactly one place (for `qa`, the run brief written by the lead). Role files stay minimal
and complementary.

## OpenSpec work

Project specs and changes are managed with OpenSpec under `openspec/` (see
`openspec/config.yaml`). The six QA capability specs live under `openspec/specs/qa/`.
The change that introduced them, `add-qa-agent-roles`, is archived with its proposal,
design, delta specs and task list under
`openspec/changes/archive/2026-12-28-add-qa-agent-roles/`.
