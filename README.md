# agent-roles

A ZCode plugin marketplace holding specialised agent-role decompositions, one plugin per
folder. The first is **`qa/`** — six complementary QA roles that run a gated pipeline where
every quality claim is backed by a command another role can re-run. The second is
**`code-review/`** — eight code-review roles that report verified, introduced-by-the-change
findings and never fix, post or approve anything themselves.

## Repository layout

| Path | Contents |
|---|---|
| [`marketplace.json`](marketplace.json) | Marketplace manifest listing the plugins |
| [`qa/`](qa/README.md) | The `qa` plugin: lead skill, five subagent roles, shared toolchain reference |
| [`code-review/`](code-review/README.md) | The `code-review` plugin: lead skill, seven subagent roles, shared toolchain reference |
| [`fixtures/py-sample/`](fixtures/py-sample/) | Small Python/pytest target used as the QA baseline |
| [`fixtures/review-sample/`](fixtures/review-sample/) | Review fixture: build script for a scratch repo with seeded defects plus `GOLDEN.md`, the answer key |
| [`openspec/`](openspec/) | Spec-driven change management (no active change; `add-qa-agent-roles` and `add-code-review-agent-roles` are archived) |

## Plugins

### qa — QA agent roles

A lead skill (`/qa-pipeline`) orchestrates from the main session and dispatches five agents:
**qa-strategist** (risk-based test plan), **qa-test-author** (black-box test authoring),
**qa-test-reviewer** (gate reviews), **qa-explorer** (optional exploratory testing) and
**qa-triage** (failure triage). Stages write artifacts to `<target>/.qa-runs/<run-id>/` with
an append-only `log.md` and a resumable `state.json`; every gate is reviewer-accepted with a
bounded round cap. See [`qa/README.md`](qa/README.md) for the pipeline, install, usage and
configuration knobs.

### code-review — code-review agent roles

A lead skill (`/code-review-pipeline`) captures scope, intent and the base revision's
conventions, runs mechanical checks, and dispatches seven agents: **code-review-correctness**
(intent conformance and behavioural defects), **code-review-security** (source-to-sink attack
paths), **code-review-design** (code health, not taste), **code-review-performance** (costs
with a stated trigger), **code-review-tests** (behaviour-to-test mapping), **code-review-conventions**
(stated rules with citations) and **code-review-verifier** (the independent gate that
re-derives every candidate before it becomes a finding). Lenses write
`candidates/<lens>.md`, the verifier writes `verified.md`, and only verifier-confirmed
findings reach the report as inline `::code-comment`s at or above the `P2` threshold.
Reviews run at `Quick` / `Standard` / `Deep` effort; the target tree is fingerprinted around
every dispatch. See [`code-review/README.md`](code-review/README.md) for the pipeline,
install, usage and configuration knobs.

### Install

1. ZCode UI → Plugin Marketplace → Add → paste this repository root (it contains
   `marketplace.json`).
2. Install the `qa` and `code-review` plugins.
3. Run `/qa-pipeline` on a target (try `fixtures/py-sample/`) or `/code-review-pipeline`
   on a change (try the scratch repo built by `fixtures/review-sample/build.py`).

Manual fallback without the marketplace: copy `<plugin>/agents/*.md` into the workspace's
`.zcode/agents/`; each lead skill can also be run manually stage by stage.

## Adding a new decomposition

Each decomposition lives in its own top-level folder with its own `README.md` and is listed
as a plugin in `marketplace.json`. Shared rules are never duplicated across roles — they live
in exactly one place (in each plugin, the run brief its lead writes). Role files stay minimal
and complementary.

## OpenSpec work

Project specs and changes are managed with OpenSpec under `openspec/` (see
`openspec/config.yaml`). The six QA capability specs live under `openspec/specs/qa/`.
The change that introduced them, `add-qa-agent-roles`, is archived with its proposal,
design, delta specs and task list under
`openspec/changes/archive/2026-12-28-add-qa-agent-roles/`.
