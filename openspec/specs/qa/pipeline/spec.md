# pipeline Specification

## Purpose

Runs QA as a gated sequence of specialised agent roles with file-based handoffs, so that quality claims are independently verified rather than self-reported.

## Requirements

### Requirement: Run directory
Each run SHALL have one directory holding the brief, plan, plan review, authoring evidence, test review, exploration notes, triage record, log, state file and final report, created with the brief, log and state file before any specialist is dispatched.

#### Scenario: Run starts
- **WHEN** the lead starts a run
- **THEN** the run directory exists with `brief.md`, `log.md` and `state.json`, and no specialist has been dispatched yet

### Requirement: Artifact ownership
Each stage artifact SHALL be written only by the role that owns that stage.

#### Scenario: Specialist finishes
- **WHEN** a specialist completes its dispatch
- **THEN** its artifact exists in the run directory and no other role's artifact has been modified

### Requirement: Artifact completeness check
Before starting the next stage, the lead SHALL check that the previous artifact exists with its required fields; a missing or incomplete artifact, or an unknown that blocks the next stage, SHALL stop the run for escalation rather than let the next role guess.

#### Scenario: No artifact returned
- **WHEN** a dispatch ends without writing its artifact
- **THEN** the lead does not dispatch the next stage and escalates, naming the missing artifact

#### Scenario: Item marked unknown
- **WHEN** a plan item lacks its oracle and is marked unknown
- **THEN** the lead escalates that item to the human before authoring starts

### Requirement: Oracle precondition
The lead SHALL start a run only when a source of expected behaviour exists (requirement, specification, documented contract or reported bug); otherwise it SHALL ask the human instead of planning.

#### Scenario: No oracle
- **WHEN** the requested scope has nothing stating expected behaviour
- **THEN** the lead asks the human for one and does not dispatch the strategist

### Requirement: Single source for shared rules
Rules shared by more than one role SHALL be stated once, in the run brief or the toolchain reference; a role's own instructions SHALL hold only what is unique to it, and every dispatch SHALL name the brief path.

#### Scenario: Dispatch
- **WHEN** the lead dispatches any specialist
- **THEN** the dispatch names the brief path and the specialist reads the brief before acting

#### Scenario: Shared rule placement
- **WHEN** a rule applies to more than one role
- **THEN** it appears in the brief or the toolchain reference and in no role instruction

### Requirement: Stage order
The pipeline SHALL run plan, plan review, authoring, test review, triage and report in that order, and exploration MAY start once the plan is accepted but SHALL finish before triage.

#### Scenario: Plan not yet accepted
- **WHEN** the plan review has not returned Accept
- **THEN** no test is authored

### Requirement: Gate handling and fix cap
A gate SHALL accept, return work to the owning role with concrete findings, or escalate; the same gate SHALL NOT iterate more than two rounds before the lead escalates.

#### Scenario: Plan sent back twice
- **WHEN** the plan review returns Revise twice without acceptance
- **THEN** the lead escalates to the human with both rounds' findings

#### Scenario: Tests rejected
- **WHEN** the test review rejects tests
- **THEN** the author receives the verdicts and reworks them, and after a second rejection the lead escalates

### Requirement: Failure routing
A failure classified as a test defect, or a flaky test whose cause is in the test, SHALL be routed to the author for repair and re-review within the fix cap; a product defect SHALL be reported, not fixed.

#### Scenario: Test defect
- **WHEN** triage classifies a failure as a test defect
- **THEN** the lead dispatches the author to repair that test and the repair goes through test review again

#### Scenario: Product defect
- **WHEN** triage confirms a product defect
- **THEN** the lead records it for the report and dispatches no fix

### Requirement: Role independence
The lead SHALL NOT write tests or issue review verdicts, an author SHALL NOT review its own tests, and a failure SHALL be triaged by a context that did not author the failing test.

#### Scenario: Failing test
- **WHEN** a test fails during the run
- **THEN** triage is dispatched to a separate triage agent rather than the author's context

#### Scenario: Verdict needed
- **WHEN** the lead needs a plan or test verdict
- **THEN** it dispatches the reviewer instead of judging itself

### Requirement: Modification scope
Roles SHALL modify only test code, test fixtures and test configuration in the target repository, plus files inside the run directory; changing product code, CI configuration or dependency manifests SHALL require explicit human authorization.

#### Scenario: Product defect found
- **WHEN** a test reveals a product defect
- **THEN** a bug report is recorded and product code is left unchanged

#### Scenario: CI change needed
- **WHEN** a passing run would require editing a CI workflow file
- **THEN** the lead requests authorization instead of editing

### Requirement: Evidence-backed status
Every status in a review, triage record or final report SHALL be `Pass`, `Fail`, `Unverified` or `Blocked`, and any status other than `Unverified` SHALL cite the command, working directory, exit code and relevant output that support it.

#### Scenario: Claim without output
- **WHEN** a claim has no captured command output behind it
- **THEN** it is reported `Unverified`

#### Scenario: Missing tool
- **WHEN** a tool needed for a check is not installed
- **THEN** the dependent claim is `Unverified` and names the missing tool

### Requirement: Human escalation
The lead SHALL stop and escalate when a gate exhausts its two rounds, when the stated oracle conflicts with the code and the plan does not resolve it, when an outward-facing action is proposed, or when a destructive operation would be needed.

#### Scenario: Oracle conflict
- **WHEN** the specification and the implementation disagree on expected behaviour and the plan gives no ruling
- **THEN** the lead escalates the conflict to the human

#### Scenario: Outward-facing action
- **WHEN** filing a defect to an external tracker, committing, pushing or opening a pull request is proposed
- **THEN** the lead asks for explicit authorization before anything is sent

### Requirement: Append-only log
The lead SHALL append every stage start, verdict, return, escalation and abort to the run log and SHALL NOT remove or rewrite earlier entries.

#### Scenario: Rejected round
- **WHEN** a round is rejected and the next round is accepted
- **THEN** the rejection remains in the log

### Requirement: Resumable state
The lead SHALL keep a state file with the latest status and supporting artifact paths per plan item, so that a new session can resume from files alone.

#### Scenario: Session replaced
- **WHEN** the lead's session is replaced mid-run
- **THEN** the new session reads the state file and log and continues from the first unfinished stage

### Requirement: Effort scaling
Strategy, authoring and test review SHALL always run; exploration and triage SHALL run only when the brief's risk assessment or the presence of failures calls for them, with the reason recorded.

#### Scenario: Small low-risk change
- **WHEN** the brief rates the change low risk and small
- **THEN** exploration is omitted and the justification is recorded in the brief

#### Scenario: Failure present
- **WHEN** any test fails or an anomaly is found
- **THEN** triage runs

### Requirement: Final report
The final report SHALL state the overall status, per-item status with links to tests and verdicts, confirmed defects by severity, quarantine proposals, residual risks and unverified claims.

#### Scenario: Run completes
- **WHEN** the run finishes
- **THEN** every plan item appears in the report with its status and artifact links

#### Scenario: Unverified item
- **WHEN** an item could not be verified
- **THEN** it is listed under unverified claims and not counted as passing
