# qa — QA agent roles

Six specialised, complementary QA roles: a lead skill that orchestrates from the main
session, and five agents (strategist, author, reviewer, explorer, triage) dispatched as
subagents. Every quality claim is backed by a command another role can re-run.

- Pipeline and shared rules: [`skills/qa-pipeline/SKILL.md`](skills/qa-pipeline/SKILL.md)
- Shared command reference: [`references/toolchain.md`](references/toolchain.md)
- Roles: [`agents/`](agents/) — strategist, test-author, test-reviewer, explorer, triage

## Pipeline

```
preconditions (oracle exists?)          ── no ──► ask the human
   │ yes                                     ▲ escalations: gate cap exhausted,
   ▼                                         │ oracle conflict, outward-facing
1 STRATEGIST ──► plan.md ──► 2 REVIEWER ─────┘ action, destructive op,
                             review-plan.md   missing artifact, tree violation
                             │ Accept?        (all routed through log.md)
                             ▼ no: back to 1, ≤2 rounds
3 AUTHOR ──► authoring.md ──► 4 REVIEWER ──► review-tests.md
    ▲ test-defect repairs      │ Accept?          │
    └──────────────────────────┘                   ▼
5 EXPLORER (optional, ≥ plan accepted) ──► exploration.md ─► 6 TRIAGE ──► triage.md + defects/
                                                                              │
7 LEAD report.md ◄── log.md (append-only) + state.json (resumable) ◄──────────┘
```

| Stage | Role | Writes | Gate to next stage |
|---|---|---|---|
| 0 Preconditions | lead | `brief.md`, `log.md`, `state.json` | oracle must exist |
| 1 Plan | qa-strategist | `plan.md` | reviewer `Accept` (≤2 rounds) |
| 2 Plan review | qa-test-reviewer | `review-plan.md` | Accept → authoring; Revise → stage 1 |
| 3 Authoring | qa-test-author | `authoring.md` | reviewer `Accept` (≤2 rounds) |
| 4 Test review | qa-test-reviewer | `review-tests.md` | Accept → tests enter the suite; Reject → stage 3 |
| 5 Exploration (optional) | qa-explorer | `exploration.md` | starts after plan accepted, ends before triage |
| 6 Triage (on failures/candidates) | qa-triage | `triage.md`, `defects/` | test defect → stage 3 repair; product defect → report only |
| 7 Report | lead | `report.md` | the human accepts |

Every status is exactly `Pass` / `Fail` / `Unverified` / `Blocked`. Shared rules (allowed
changes, no weakening of tests, status vocabulary, evidence format, nothing leaves the
machine, stop on oracle conflict) live only in the run brief, which the lead writes once per
run and names in every dispatch.

## Install (ZCode UI)

1. Plugin Marketplace → Add → paste this repository root (it contains `marketplace.json`).
2. Install the `qa` plugin.
3. In a new task, run `/qa-pipeline` on a target (try `fixtures/py-sample/`).

Manual fallback (no marketplace): copy `qa/agents/*.md` into the workspace's
`.zcode/agents/` (re-sync by hand after updates) — role dispatches then work; the lead skill
runs from the repo copy or from `.zcode/skills/`. Without any dispatch, use the lead skill's
**manual fallback**: run each role's procedure by hand, keeping all gates.

## Usage

- From the main session: `/qa-pipeline` — or just ask for a QA run on a target path.
- The run writes `<target>/.qa-runs/<run-id>/` with `brief.md`, `plan.md`, `review-plan.md`,
  `authoring.md`, `review-tests.md`, `exploration.md`, `triage.md`, `defects/`, `log.md`,
  `state.json`, `report.md`. Committing the run directory is your choice (the fixture's
  `.gitignore` excludes it).
- Smoke test: `cd fixtures/py-sample && py -m pytest` — 10 tests, green on the starter suite.

## Configuration knobs

- **Gate cap** — rounds per gate; default 2, override in the brief's `Gate cap` section.
- **Effort level** — `core` (strategy, authoring, review always) or `full` (adds exploration
  and triage when risk or failures call for them); set in the brief.
- **Reviewer model** — agent frontmatter accepts `model` and `thoughtLevel`; role files ship
  with `model` omitted (host default) and `thoughtLevel: max` on strategist, reviewer and
  triage. Point the reviewer at a different model family by editing
  `qa/agents/qa-test-reviewer.md` frontmatter.

## Host notes

Verified against the local ZCode installation (2026-12-28):

- **Skill-relative paths: verified.** A workspace `.zcode/skills/<name>/` skill hot-loads into
  the session; the loaded content states its base directory, and a file under
  `<base>/references/` is readable through it. `qa-pipeline`'s pointer to
  `../../references/toolchain.md` therefore resolves. (Installed-plugin skills use the same
  base-directory mechanism — confirm after the first marketplace install.)
- **Agent dispatch path: verified via workspace copy.** `.zcode/agents/qa-strategist.md`
  (a synced copy of `qa/agents/qa-strategist.md`) registers `qa-strategist` as a subagent
  type in new tasks. Sessions opened before the file exists do not see it; a session started
  after does. The copy must be re-synced by hand after any change to the plugin file until
  the plugin is installed from the marketplace.
- **`tools` list enforcement: enforced for registered agents, not for prompt adoption.**
  Registered `qa-strategist` (workspace `.zcode/agents/` copy) dispatched with
  `tools: [Read, Bash, Write]`: an `Edit` attempt was blocked before invocation — the agent
  saw only `Read`, `Bash`, `Write` (and the host's return tool), so the out-of-list tool did
  not exist to call (probed 2026-12-28, mechanical evidence in the run directory
  `tools-probe/probe-registered2.txt`, content unchanged at `probe`). Contrast: a
  general-purpose dispatch that merely adopts the role file as prompt content is **not**
  restricted — the same `Edit` attempt succeeded there (`tools-probe/probe.txt`,
  content `probe-edited`).
- **Go path: `Unverified`.** No Go toolchain on this machine; every Go entry in
  `references/toolchain.md` is docs-verified only.
- **Windows:** bare `python` is the Microsoft Store stub; use the `py` launcher
  (Python 3.14.0). `pytest` 9.2.0, `pytest-cov` 7.1.0 and `coverage` installed locally for
  verification; mutmut and pytest-repeat are not installed.

## Key sources

The evidence behind each design decision (role split, gates and caps, black-box authoring,
mechanical evidence, integrity controls) is collected in the change's
[design.md](../openspec/changes/archive/2026-12-28-add-qa-agent-roles/design.md) — see its *Research grounding*
table (~90 primary sources, marks for what was opened and read).
