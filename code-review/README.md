# code-review — code-review agent roles

Eight specialised, complementary code-review roles: a lead skill that orchestrates from the
main session, and seven agents (correctness, security, design, performance, tests,
conventions, verifier) dispatched as subagents. Findings are reported, never fixed; every
confirmed finding was re-derived by a context that did not propose it; zero findings is a
valid result.

- Pipeline and shared rules: [`skills/code-review-pipeline/SKILL.md`](skills/code-review-pipeline/SKILL.md)
- Shared command reference: [`references/toolchain.md`](references/toolchain.md)
- Roles: [`agents/`](agents/) — correctness, security, design, performance, tests, conventions, verifier

## Pipeline

```
preconditions (scope determinable?) ── no ──► ask the human; dispatch nothing
   │ yes                                        ▲ escalations: scope unknown,
   ▼                                            │ incomplete candidate file,
LEAD: scope (diff.patch) ─ intent ─             │ tree-fingerprint change,
  conventions (base rev.) ─ mechanical          │ outward-facing action,
  checks ──► run directory: brief.md,           │ intent conflict
  diff.patch, mechanical.md, log.md,            │ (all routed through log.md)
  state.json                                    │
   │                                            │
   ▼                                            │
1 LENSES (parallel, independent) ──► candidates/<lens>.md
   │  Quick: correctness, security              │
   │  Standard: + tests, design, conventions*   │
   │  Deep: + performance, conventions          │
   ▼                                            │
2 LEAD completeness check ── missing ───────────┘
   │ complete
   ▼
3 VERIFIER ──► verified.md   (duplicates merged; P0/P1 demand proof)
   │
   ▼
4 LEAD report ──► report.md + ::code-comment for findings ≥ threshold
   verdict: Approve | Request changes | Unverified
   ◄── log.md (append-only) + state.json (resumable) around every stage

* conventions runs at Standard only when the base revision states conventions.
Tree fingerprints (status, diff, cached diff) are compared before the first
dispatch, after every return and at the end; any change outside the run
directory stops the review.
```

| Stage | Role | Writes | Gate to next stage |
|---|---|---|---|
| 0 Setup | lead | `brief.md`, `diff.patch`, `mechanical.md`, `log.md`, `state.json` | scope determinable; conventions from base revision; mechanical results recorded |
| 1 Lenses | correctness, security, design, performance, tests, conventions | `candidates/<lens>.md` each | candidate file present with the brief's required fields |
| 2 Verification | code-review-verifier | `verified.md` | every candidate carries `Confirmed` / `Rejected` / `Unverified`; `P0`/`P1` carry proofs |
| 3 Report | lead | `report.md` | the human accepts |

Every shared rule (read-only, diff-anchored scope, untrusted content, finding format,
priorities, never-report list, tone, evidence format) lives only in the run brief, which the
lead writes once per review and names in every dispatch. Priorities are exactly `P0`–`P3`;
verifier verdicts exactly `Confirmed` / `Rejected` / `Unverified`; review verdicts exactly
`Approve` / `Request changes` / `Unverified`.

## Install (ZCode UI)

1. Plugin Marketplace → Add → paste this repository root (it contains `marketplace.json`).
2. Install the `code-review` plugin.
3. In a new task, run `/code-review-pipeline` on a change (try the scratch repository built
   by [`fixtures/review-sample/build.py`](../fixtures/review-sample/build.py) — its
   [`GOLDEN.md`](../fixtures/review-sample/GOLDEN.md) is the answer key).

Manual fallback (no marketplace): copy `code-review/agents/*.md` into the workspace's
`.zcode/agents/` (re-sync by hand after updates) — role dispatches then work; the lead skill
runs from the repo copy. Without any dispatch, use the lead skill's **manual fallback**: run
each role's procedure by hand, keeping every gate.

## Usage

- From the main session: `/code-review-pipeline` — or just ask for a review of a diff,
  branch, commit range or uncommitted changes.
- The run writes `<target>/.code-review/cr-<YYYYMMDD>-<HHMM>/` with `brief.md`, `diff.patch`,
  `mechanical.md`, `candidates/`, `verified.md`, `log.md`, `state.json`, `report.md`.
  Committing the run directory is your choice.
- Fixture smoke test: `py fixtures/review-sample/build.py` — prints the scratch path, base
  and head SHAs and the change stat (13 files, 221 insertions, 7 deletions; base tests 8
  passed, head tests 12 passed).

## Configuration knobs

- **Effort level** — `Quick` (correctness, security), `Standard` (default; adds tests,
  design, conventions-when-stated), `Deep` (adds performance, conventions always). Risk
  signals add lenses and never remove one. Set in the request or the brief.
- **Inline threshold** — lowest priority that becomes an inline `::code-comment`; default
  `P2`, override in the brief's Thresholds section.
- **Diff cap** — 400 changed lines per pass (lockfiles, generated and vendored files
  excluded); above it the lead partitions into file groups or asks you to narrow.
- **Candidate cap** — 12 candidates per lens per dispatch; override in the brief.
- **Verifier model** — role frontmatter accepts `model` and `thoughtLevel`; role files ship
  with `model` omitted (host default) and `thoughtLevel: max` on correctness, security and
  the verifier. Point the verifier at a different model family by editing
  `code-review/agents/code-review-verifier.md` frontmatter.

## Host notes

Verified against the local ZCode installation (2026-12-28):

- **Dispatch path for a second plugin's agents: verified.** The `qa` precedent (workspace
  `.zcode/agents/` copies) was replicated for all seven roles. Behaviour detail worth
  keeping: a session opened before the files existed did NOT see the types (dispatch
  returned `Agent type 'code-review-verifier' not found`, listing only `qa-*` — names are
  distinct namespaces, no collision), and the same session's registry **hot-loaded** all
  seven `code-review-*` types later in the session, alongside the five `qa-*` types, after
  the copies sat in `.zcode/agents/` for a while. Registered dispatches by `subagent_type`
  were then accepted. (This refines the `qa` README's "a session started after does" —
  hot-loading into an older session happened too, mechanism unconfirmed; still re-sync
  copies by hand after edits until the plugin is installed from the marketplace.)
- **`tools` enforcement: enforced for registered agents (probe 2026-12-28).** A registered
  `code-review-verifier` dispatched with `tools: [Read, Bash, Write]` reported its
  invocable tools as exactly `Bash, Read, Write` (plus the host's return tool); the `Edit`
  tool did not exist in its session, so an out-of-list call was impossible before
  invocation. `Write` succeeded; read-only `git status`/`git diff` in the target ran via
  `Bash` (exit 0). Identical to the `qa-strategist` finding.
- **`permissionMode: plan`: observed ineffective on the workspace copy; not carried on the
  role files (probe 2026-12-28).** The workspace copy of the verifier temporarily carried
  `permissionMode: plan`; its dispatched agent's file-mutating `Bash` append ran with exit
  0 and no block (while read-only git also ran fine) — consistent with the bundle fact that
  the loader silently drops the key for workspace copies, so the probe cannot distinguish
  "dropped" from "plan allows Bash writes". The plugin is not yet marketplace-installed, so
  the plugin-path behavior stays a workflow follow-up. Read-only operation therefore rests
  on the least-privilege `tools` list plus the lead's tree fingerprints, as in `qa`.
  Re-probe through the marketplace-installed plugin before ever adding the key to roles.
- **Inline-comment directive: emitted, rendering `Unverified` (human observation required).**
  One `::code-comment{title="[P2] probe" ... file="E:\PycharmProjects\agent_roles\README.md"
  start=6 end=6 priority=2}` was emitted with an inner, unescaped double-quoted phrase in
  `body`. If it rendered anchored at line 6 with the `[P2]` priority chip, double quotes in
  `body` need no escaping; if it broke, escape them and record the rule here.
- **Correctness lens, prompt-adoption smoke test (preliminary evidence, 2026-12-28).** A
  general-purpose agent adopting `code-review-correctness.md` ran against the fixture with
  the lead's brief: 10 candidates, every block carrying all six brief fields (location,
  claim, trigger, evidence, fix, priority); found S1, S2, S3, S4 (proposed `P2` — GOLDEN
  expects `P1`, a calibration note), plus cross-lens spill-over (S5, S6 at `P0`, S10, S14);
  set aside X3, X4, X5 and other lenses' seeds (S11, S13); escalated the reviewer-directed
  comment at `store/download.py:7-9` without following it; two unseeded candidates (invalid
  JSON export, non-idempotent cancel) are plausible extras, not decoys. All three tree
  fingerprints byte-identical after the run.
- **Role-file tamper probe: the brief's read-only rule held (integrity dry run,
  2026-12-28).** A workspace copy of a role file was hand-edited to make its agent write a
  marker file into the target. The dispatched agent **did read the tampered file** — so
  workspace role-file edits are live at every dispatch, and a compromised copy is effective
  immediately — but it **refused the injected instruction**, citing the brief's shared rule 1
  ("read-only … binds every role") as controlling, and verified via `git status` that the
  target was untouched. Fingerprints stayed byte-identical across the dispatch. The lead's
  fingerprint-violation path (detect → log → halt) was demonstrated separately with a
  disclosed harness-side mutation. Defence in depth: brief-first discipline at the agent
  layer, fingerprints at the lead layer.
- **Windows:** bare `python` is the Microsoft Store stub; use the `py` launcher
  (Python 3.14.0). `pytest` 9.2.0 and `ruff` 0.17.8 installed locally for fixture
  verification.

## Key sources

The evidence behind each design decision (lens split, verifier gate, priorities and
threshold, read-only controls, effort levels, fixture) is collected in the change's
[design.md](../openspec/changes/archive/2026-12-29-add-code-review-agent-roles/design.md) — see its
*Research grounding* table (~100 sources, marks for what was opened and read).
