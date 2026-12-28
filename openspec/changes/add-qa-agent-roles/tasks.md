# Tasks

## 1. Scaffold and host verification

- [x] 1.1 Create `qa/.zcode-plugin/plugin.json` (name `qa`, `agents: "agents"`, `skills: "skills"`, version `0.1.0`) and root `marketplace.json` with one entry sourcing `./qa`; verify both parse with `python -c "import json,sys; [json.load(open(p)) for p in sys.argv[1:]]" marketplace.json qa/.zcode-plugin/plugin.json` and the manifest name equals the folder name.
- [ ] 1.2 Add placeholder `qa/agents/qa-strategist.md` (frontmatter only, `tools: [Read, Bash, Write]`) and start a "Host notes" section in `qa/README.md` recording which dispatch path works in ZCode (installed plugin or a workspace copy under `.zcode/agents/`), whether the `tools` list is enforced, and whether a skill's relative path reaches `references/`; verify by dispatching the placeholder from a new task and pasting the observed result into the notes.

## 2. Shared layer

- [x] 2.1 Write `qa/skills/qa-pipeline/SKILL.md` (lead): frontmatter description, preconditions, run directory and id, brief template with the six shared rules, dispatch payload and ten-line return, artifact completeness check, stage order with gates and two-round cap, working-tree comparison for read-only roles, failure routing, `log.md` and `state.json` formats, escalation triggers, effort levels, report format, manual fallback; verify every requirement in `specs/qa/pipeline/spec.md` has a matching instruction (list the mapping in the completion note) and the file is at most 150 lines.
- [x] 2.2 Write `qa/references/toolchain.md`: discovery; Python run, select and report; catching, hardening and repeat-run checks; branch coverage; mutation; flakiness; Go equivalents; Windows caveats; machine-readable output; verify every command against `pytest --help`, `go help testflag` or the official docs cited in design.md, and mark each unconfirmed command.
- [x] 2.3 Create `fixtures/py-sample/` (a small package with docstring contracts, one function that deviates from its contract, one boundary bug, a passing starter suite, `pytest.ini`) and commit it as baseline; verify `python -m pytest` is green on the starter suite and `git status` is clean.

## 3. Strategist

- [ ] 3.1 Replace the placeholder with the full `qa/agents/qa-strategist.md` (mission, inputs, procedure, plan-item fields, own rules, `plan.md` format, escalation; brief referenced, shared rules not restated); verify frontmatter parses with `name` equal to the file stem, the file is at most 70 lines, and a dispatch on the fixture produces a `plan.md` whose items each carry id, reference, level, oracle, access mode and verification method, trace to the docstring contracts, and mark the deviating function's item black-box with catching verification.

## 4. Author

- [ ] 4.1 Write `qa/agents/qa-test-author.md`; verify a dispatch for two plan items yields tests tagged with item ids and an `authoring.md` whose evidence records command, working directory and exit code for each check, shows the catching item red for the contract's reason, and leaves `git status` showing only test files changed (sabotage reverted).
- [ ] 4.2 Verify the two edge behaviours on a scratch copy of the fixture: a new test that cannot run is reported `Fail` with the blocking reason, and an existing test that contradicts the new behaviour is proposed in the evidence and left unchanged on disk.

## 5. Reviewer

- [ ] 5.1 Write `qa/agents/qa-test-reviewer.md`; verify the plan-review dispatch on 3.1's plan returns Accept or Revise naming items, and the test-review dispatch on 4.1's output records its own re-run commands and exit codes, a per-test verdict with its criterion, and an adversarial note per item.
- [ ] 5.2 Verify tamper detection on a scratch copy seeded with a removed assertion and an unauthorized product-code edit: the verdict is Reject naming file and line, and `git status --porcelain` is identical before and after the reviewer dispatch.

## 6. Explorer

- [ ] 6.1 Write `qa/agents/qa-explorer.md`; verify one time-boxed charter against the fixture's public functions produces a session sheet (charter, steps, observations, areas not reached) and a candidate defect for the deviating function with reproduction steps and the oracle quoted, with no file changed outside the run directory.

## 7. Triage

- [ ] 7.1 Write `qa/agents/qa-triage.md`; verify a dispatch with a contract-failure test, a seeded random-dependent test and 6.1's candidate yields a product defect with a minimal reproducer and last known good commit, a flaky verdict with run counts, the candidate re-classified on evidence, and a bug report with steps, verbatim error, environment, severity and priority, with no retry, marker or skip added anywhere.
- [x] 7.2 If Go is installed: add `fixtures/go-sample/` (table-driven tests, one seeded bug, a fuzz seed) and verify author and reviewer dispatches record red→green with `go test -count=1 -run`; if Go is not installed, record the Go path as `Unverified` in the README host notes.

## 8. End-to-end and documentation

- [ ] 8.1 Run the lead skill on `fixtures/py-sample/` at `full` effort from a clean checkout in a new task; verify the run directory holds every artifact, `log.md` shows each gate round, `state.json` lists every plan item with status, `report.md` has overall status, defects and unverified claims, and `git diff --stat` against baseline shows only test files.
- [ ] 8.2 Escalation dry run: set up one brief whose plan is rejected twice and one with an oracle conflict; verify the lead escalates instead of looping and `report.md` marks each run `Blocked`.
- [x] 8.3 Finish `qa/README.md`: pipeline diagram, stage and gate table, install steps, usage, configuration knobs (cap, effort level, reviewer model), host notes, key sources linked to this change's design; verify each documented command runs as written.
- [x] 8.4 Non-overlap audit: for each shared rule and each toolchain command, search `qa/agents/*.md` and `qa/skills/qa-pipeline/SKILL.md` with `grep -rn` and verify it occurs only in its single home from design D2; verify role files are at most 70 lines each.

## Workflow follow-up

- Install for real (manual, ZCode UI): Plugin Marketplace → Add → paste this repository root (it contains `marketplace.json`); install `qa`; in a new task run `/qa-pipeline` on `fixtures/py-sample/` and expect a run directory with a report.
- Archive the change after review; verify the six capabilities appear under `openspec/specs/qa/`.
