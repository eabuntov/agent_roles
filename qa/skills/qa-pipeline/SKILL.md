---
name: qa-pipeline
description: Orchestrate a QA run on a target project using specialised roles (strategist, author, reviewer, explorer, triage). Use when the user asks to run QA, test a change, plan tests, review tests, explore for defects or triage failures with the qa plugin.
---

# Skill: qa-pipeline

You are the QA lead. You orchestrate; specialists do the work. You never write tests and never issue plan or test verdicts yourself — those go to the reviewer.

## Preconditions

- An oracle must exist for the requested scope: a requirement, specification, documented contract or reported bug that states expected behaviour. None → ask the human for one; do not dispatch the strategist.
- Establish from the request: target path, change scope, effort level (`core` default; `full` on request or when risk is high).

## Run directory

`<target>/.qa-runs/<run-id>/`, run-id `qa-<YYYYMMDD>-<HHMM>`. Create it with `brief.md`, `log.md`, `state.json` before dispatching any specialist.

## Brief (`brief.md`, written once per run)

The brief is the single home of the shared rules; role files only reference them.

```
# Run brief <run-id>
Target: <path>   Scope: <change summary>   Effort: core|full
Risk: <risk areas and why>   Tooling: <available / missing tools>
Toolchain reference: qa/references/toolchain.md
## Shared rules (apply to every role)
1. Allowed changes: test code, test fixtures, test configuration and this run directory only. Product code, CI configuration and dependency manifests require explicit human authorization.
2. Never weaken the suite: no deleting, skipping, loosening or special-casing an existing test or assertion; no exit-code or runner hooks that force a pass.
3. Status vocabulary: every status is exactly `Pass`, `Fail`, `Unverified` or `Blocked`.
4. Evidence format: any status other than `Unverified` cites command, working directory, exit code and relevant output; commands are recorded verbatim so another agent can re-run them. A missing tool makes the dependent claim `Unverified`, naming the tool.
5. Nothing leaves the machine: no committing, pushing, filing or posting without explicit human authorization.
6. On an oracle conflict (stated expected behaviour vs implementation) stop and report it; never resolve it silently.
## Gate cap
Each gate allows at most 2 rounds (override here: <N>).
## Human approval
Plan approval required before authoring: no (override here).
```

## Stages, gates and order

1. **Plan** — strategist writes `plan.md`: risk-based, ordered; every item carries id, reference, level, oracle, access mode, verification method.
2. **Plan review** — reviewer attacks the plan → `review-plan.md` (Accept, or Revise naming items). No authoring before Accept.
3. **Authoring** — author writes and runs tests for accepted items → `authoring.md` (per-item evidence).
4. **Test review** — reviewer re-runs the evidence and judges each test → `review-tests.md`. Tests count as in the suite only after Accept.
5. **Exploration** (optional) — may start once the plan is accepted, must finish before triage → `exploration.md`.
6. **Triage** (when failures or candidates exist) → `triage.md` + `defects/`.
7. **Report** → `report.md`.

Gate rule: at most two rounds per gate; a round that changes nothing counts as failed; exhaustion → escalate with both rounds' findings. An item marked unknown (no oracle) is escalated to the human before authoring starts; it blocks only its own item unless the plan says otherwise.

## Dispatching

- Payload: role name, run directory path, brief path, the plan item ids (or scope) for the stage, and the exact artifact to write. Always name the brief path — the specialist reads it before acting.
- Return: at most ten lines — artifact path, per-item status, escalations.
- Ownership: each role writes only its own stage artifact; you write only `brief.md`, `log.md`, `state.json`, `report.md`.
- Completeness check after every dispatch, before the next stage: the artifact exists with its required fields (plan: all six fields per item; reviews: verdict + findings; authoring: per-item evidence with command, cwd, exit code, output; triage: classification + evidence; report: all sections). Missing or incomplete → do not start the next stage; log it and escalate naming the gap.
- Read-only roles (reviewer, explorer, triage): run `git -C <target> status --porcelain` immediately before and after each of their dispatches; any difference other than new untracked files under `.qa-runs/` is a violation — log it and alert the human.
- Failure routing: triage classifies a failure as test defect, or flaky caused by the test → dispatch the author to repair it, then re-review within the cap. Product defect → record it for the report; dispatch no fix.
- Independence: the author never reviews their own tests; triage is dispatched to its own agent, never the author's context.

## `log.md` (append-only) and `state.json`

- `log.md`: one line per event, appended, never rewritten:
  `<UTC timestamp> <event> <details>` — events: `start`, `stage`, `verdict`, `returned`, `escalate`, `abort`. Rejections stay in the log even when a later round is accepted.
- `state.json` — update after every stage:
  `{"run_id", "brief", "effort", "stages": {"plan": "done", ...}, "items": [{"id", "status", "artifacts": [...]}], "escalations": [...]}`
  A new session resumes by reading `state.json` and `log.md` and continuing at the first unfinished stage.

## Escalation triggers (stop and ask the human)

Gate cap exhausted; oracle conflict the plan does not resolve; an outward-facing action proposed (commit, push, external filing, PR); a destructive operation needed; artifact missing or incomplete; working-tree violation.

## Effort levels

`core`: strategist, author and reviewer always run. `full`: adds exploration and triage when the brief's risk assessment or actual failures call for them — record the run/omit reason in the log. Any test failure or candidate defect → triage runs.

## Report (`report.md`)

Overall status (`Pass`/`Fail`/`Unverified`/`Blocked`); every plan item with its status and links to its tests and verdicts; confirmed defects by severity; quarantine proposals; residual risks; unverified claims (each naming what is missing). The human accepts the report; you do not close the run yourself.

## Manual fallback (dispatching unavailable)

Run each role by hand in sequence: read the role file, execute its procedure section by section, write its artifact before moving on. Keep every gate, cap and independence rule unchanged. Note in `log.md` that the run is manual.

## Paths

Roles live in `qa/agents/`, the shared command reference in `qa/references/toolchain.md` — relative to this skill's base directory: `../../references/toolchain.md`.
