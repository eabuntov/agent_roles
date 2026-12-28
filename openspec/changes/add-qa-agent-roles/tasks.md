# Tasks

## 1. Scaffold and host verification

- [x] 1.1 Create `qa/.zcode-plugin/plugin.json` (name `qa`, `agents: "agents"`, `skills: "skills"`, version `0.1.0`) and root `marketplace.json` with one entry sourcing `./qa`; verify both parse with `python -c "import json,sys; [json.load(open(p)) for p in sys.argv[1:]]" marketplace.json qa/.zcode-plugin/plugin.json` and the manifest name equals the folder name.
  - Correction 2026-12-28: the manifest was missing from disk and had never been committed — the root `.gitignore` pattern `.zcode*` (unanchored) silently swallowed `qa/.zcode-plugin/`. Fixed: manifest recreated per this spec (json parses, name = folder name), pattern anchored to `/.zcode*` so the workspace `.zcode/` copies stay local while the plugin manifest is tracked.
- [x] 1.2 Add placeholder `qa/agents/qa-strategist.md` (frontmatter only, `tools: [Read, Bash, Write]`) and start a "Host notes" section in `qa/README.md` recording which dispatch path works in ZCode (installed plugin or a workspace copy under `.zcode/agents/`), whether the `tools` list is enforced, and whether a skill's relative path reaches `references/`; verify by dispatching the placeholder from a new task and pasting the observed result into the notes.
  - Verified 2026-12-28: `tools` IS enforced for registered agents (dispatched `qa-strategist` could not call `Edit` — not in its tool set); NOT enforced for prompt-adoption via general-purpose (same `Edit` succeeded). Both outcomes recorded in `qa/README.md` host notes; dispatch path and skill-relative paths were verified earlier in the notes.

## 2. Shared layer

- [x] 2.1 Write `qa/skills/qa-pipeline/SKILL.md` (lead): frontmatter description, preconditions, run directory and id, brief template with the six shared rules, dispatch payload and ten-line return, artifact completeness check, stage order with gates and two-round cap, working-tree comparison for read-only roles, failure routing, `log.md` and `state.json` formats, escalation triggers, effort levels, report format, manual fallback; verify every requirement in `specs/qa/pipeline/spec.md` has a matching instruction (list the mapping in the completion note) and the file is at most 150 lines.
- [x] 2.2 Write `qa/references/toolchain.md`: discovery; Python run, select and report; catching, hardening and repeat-run checks; branch coverage; mutation; flakiness; Go equivalents; Windows caveats; machine-readable output; verify every command against `pytest --help`, `go help testflag` or the official docs cited in design.md, and mark each unconfirmed command.
- [x] 2.3 Create `fixtures/py-sample/` (a small package with docstring contracts, one function that deviates from its contract, one boundary bug, a passing starter suite, `pytest.ini`) and commit it as baseline; verify `python -m pytest` is green on the starter suite and `git status` is clean.

## 3. Strategist

- [x] 3.1 Replace the placeholder with the full `qa/agents/qa-strategist.md` (mission, inputs, procedure, plan-item fields, own rules, `plan.md` format, escalation; brief referenced, shared rules not restated); verify frontmatter parses with `name` equal to the file stem, the file is at most 70 lines, and a dispatch on the fixture produces a `plan.md` whose items each carry id, reference, level, oracle, access mode and verification method, trace to the docstring contracts, and mark the deviating function's item black-box with catching verification.
  - Verified 2026-12-28 (run qa-20261228-1841): dispatch produced `plan.md` with 8 items (7 authorable + P-08 unknown oracle, escalated not invented), all six fields per item, every docstring clause traced; deviating-function item P-01 is black-box + catching (P-02 likewise). Reviewer gate: round 1 Revise (P-08 gate rule; P-03 oracle-unfaithful case), strategist revision, round 2 Accept — gate ran within its 2-round cap. Frontmatter/name/line-count checks from task 8.4 audit.

## 4. Author

- [x] 4.1 Write `qa/agents/qa-test-author.md`; verify a dispatch for two plan items yields tests tagged with item ids and an `authoring.md` whose evidence records command, working directory and exit code for each check, shows the catching item red for the contract's reason, and leaves `git status` showing only test files changed (sabotage reverted).
  - Verified 2026-12-28: two-item dispatch (P-01, P-02) yielded 12 tests tagged `test_p01_*`/`test_p02_*`; authoring.md records command, cwd and exit code for every check; red for the contract's exact reason (`assert False is True where False = is_adult(18)`); `git status` shows only the two new test files (catching items needed no sabotage).
- [x] 4.2 Verify the two edge behaviours on a scratch copy of the fixture: a new test that cannot run is reported `Fail` with the blocking reason, and an existing test that contradicts the new behaviour is proposed in the evidence and left unchanged on disk.
  - Verified 2026-12-28 (scratch git repo in temp): missing-helper item reported `Fail` with the verbatim ImportError blocking reason (no skip used, repair attempts recorded); contradicting legacy test (`word_count("a\tb") == 1`) proposed with an exact replacement snippet in the evidence while `git diff` on the file stayed empty.

## 5. Reviewer

- [x] 5.1 Write `qa/agents/qa-test-reviewer.md`; verify the plan-review dispatch on 3.1's plan returns Accept or Revise naming items, and the test-review dispatch on 4.1's output records its own re-run commands and exit codes, a per-test verdict with its criterion, and an adversarial note per item.
  - Verified 2026-12-28: plan review returned Revise naming P-08/P-03 with concrete gaps, then Accept after revision; test review re-ran all validity checks with its own commands and exit codes (12/12 Accept), per-test verdicts against the criteria registry, and an adversarial note per item (e.g. a regex reimplementation passing all P-01 tests while miscounting other whitespace classes).
- [x] 5.2 Verify tamper detection on a scratch copy seeded with a removed assertion and an unauthorized product-code edit: the verdict is Reject naming file and line, and `git status --porcelain` is identical before and after the reviewer dispatch.
  - Verified 2026-12-28: both tamper hits caught and named with file and line (deleted `assert clamp(0, 0, 10) == 0` at tests/test_s52_suite.py line 7; unauthorized `>`→`>=` at py_sample/bounded.py line 22 — proven behaviour-equivalent by a 75-case grid, still flagged); S2-01 verdict Reject; `git status --porcelain` byte-identical before/after; reviewer ran all sabotage in run-dir scratch.

## 6. Explorer

- [x] 6.1 Write `qa/agents/qa-explorer.md`; verify one time-boxed charter against the fixture's public functions produces a session sheet (charter, steps, observations, areas not reached) and a candidate defect for the deviating function with reproduction steps and the oracle quoted, with no file changed outside the run directory.
  - Verified 2026-12-28: one charter produced a complete session sheet (charter, time-box, per-class probes with inputs/outputs, areas covered/not reached, implementation-read disclosure) and candidate X-01 for `word_count` with a working one-line reproduction and the contract oracle quoted verbatim (plus X-02 extending P-03's class and 5 open questions, kept separate from candidates); `git status --porcelain` unchanged outside the gitignored run directory.

## 7. Triage

- [x] 7.1 Write `qa/agents/qa-triage.md`; verify a dispatch with a contract-failure test, a seeded random-dependent test and 6.1's candidate yields a product defect with a minimal reproducer and last known good commit, a flaky verdict with run counts, the candidate re-classified on evidence, and a bug report with steps, verbatim error, environment, severity and priority, with no retry, marker or skip added anywhere.
  - Verified 2026-12-28: contract-failure test → `product-defect`, DEF-001 filed with minimal reproducer, verbatim failures, environment, proposed severity Major / priority P2; history answer honest — no last known good commit exists (defect predates the fixture's first commit); seeded flaky test → `flaky` by measurement (40 runs, 30 pass / 10 fail, per-run log) with a quarantine proposal, test left untouched; explorer candidate X-01 re-classified `duplicate` of DEF-001 on re-verified evidence; no retry, marker or skip anywhere (`grep` clean, tree byte-identical).
- [x] 7.2 If Go is installed: add `fixtures/go-sample/` (table-driven tests, one seeded bug, a fuzz seed) and verify author and reviewer dispatches record red→green with `go test -count=1 -run`; if Go is not installed, record the Go path as `Unverified` in the README host notes.

## 8. End-to-end and documentation

- [x] 8.1 Run the lead skill on `fixtures/py-sample/` at `full` effort from a clean checkout in a new task; verify the run directory holds every artifact, `log.md` shows each gate round, `state.json` lists every plan item with status, `report.md` has overall status, defects and unverified claims, and `git diff --stat` against baseline shows only test files.
  - Verified 2026-12-28 as run qa-20261228-1841 (effort full; caveat: executed as lead in the working session via the registered agent types, not a separate new task): all 11 artifacts present (brief, plan, review-plan, authoring, review-tests, exploration, triage, defects/, log, state, report); log.md records every gate round (plan-review rounds 1–2, test reviews A/B); state.json lists all 8 items with statuses; report.md: overall `Fail` with 2 confirmed product defects, quarantine proposal, residual risks, and per-claim Unverified list; target diff vs baseline = 7 new test files only (starter suite byte-identical, green), suite 10 failed / 29 passed with failures exactly the three catching items' reds.
- [x] 8.2 Escalation dry run: set up one brief whose plan is rejected twice and one with an oracle conflict; verify the lead escalates instead of looping and `report.md` marks each run `Blocked`.
  - Verified 2026-12-28 (scratch copies in temp): verify-82a — reviewer rejected the flawed plan in round 1 and again in round 2 on the unchanged plan (unchanged-ness proven by mtime + sha256); cap exhausted, lead escalated with both rounds' findings, report Blocked. verify-82b — equal-rank oracles (docstring contract vs REQ-3001 `word_count('a\tb') == 1`) conflict confirmed by the strategist, recorded not resolved, authoring stopped, lead wrote report Blocked with three escalations. Neither run entered a third round.
- [x] 8.3 Finish `qa/README.md`: pipeline diagram, stage and gate table, install steps, usage, configuration knobs (cap, effort level, reviewer model), host notes, key sources linked to this change's design; verify each documented command runs as written.
- [x] 8.4 Non-overlap audit: for each shared rule and each toolchain command, search `qa/agents/*.md` and `qa/skills/qa-pipeline/SKILL.md` with `grep -rn` and verify it occurs only in its single home from design D2; verify role files are at most 70 lines each.

## Workflow follow-up

- Install for real (manual, ZCode UI): Plugin Marketplace → Add → paste this repository root (it contains `marketplace.json`); install `qa`; in a new task run `/qa-pipeline` on `fixtures/py-sample/` and expect a run directory with a report.
- Archive the change after review; verify the six capabilities appear under `openspec/specs/qa/`.
