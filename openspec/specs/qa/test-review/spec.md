# test-review Specification

## Purpose

Provides the pipeline's independent, read-only judgement: it attacks the plan before tests exist and verifies authored tests by re-running evidence instead of trusting the author.

## Requirements

### Requirement: Plan review before authoring
Before any test is written, the reviewer SHALL attack the plan for untraced requirements, missing negative, boundary and error cases, wrong test level, missing oracles and over-scoping, returning Accept or Revise with concrete gaps.

#### Scenario: Missing oracle
- **WHEN** a plan item has no oracle
- **THEN** the verdict is Revise and names the item

#### Scenario: Complete plan
- **WHEN** every in-scope requirement is traced and each item has level, oracle, access mode and verification method
- **THEN** the verdict is Accept

### Requirement: Independent re-verification
The reviewer SHALL re-run the validity checks itself for every plan item, including the pre-fix failure where that state can be reproduced, and SHALL base verdicts on its own output rather than the author's evidence.

#### Scenario: Claimed pre-fix failure
- **WHEN** the author's evidence claims a test fails before the fix
- **THEN** the reviewer reproduces the failure and records its own command and exit code

#### Scenario: Pre-fix state unavailable
- **WHEN** the pre-fix state cannot be reproduced
- **THEN** that proof is marked `Unverified`

#### Scenario: Catching item
- **WHEN** an item is catching and the reproduced pre-fix failure differs from the oracle's expected failure
- **THEN** the test is rejected as failing for the wrong reason

### Requirement: Fixed criteria registry
Each test SHALL be judged against the same registry: traced to a plan item, oracle-faithful, meaningful assertions, deterministic, isolated, readable, non-redundant, idiomatic for the language and repository, and free of hard-coded or special-cased values.

#### Scenario: Behaviour broken, test passes
- **WHEN** a test still passes after the reviewer breaks the behaviour it claims to cover
- **THEN** it fails the meaningful-assertions criterion

### Requirement: Adversarial check
For each plan item the reviewer SHALL record which production-code change the tests would not detect, and SHALL use that answer to judge assertion strength.

#### Scenario: Undetected off-by-one
- **WHEN** an off-by-one in the changed code would leave all of an item's tests passing
- **THEN** the item's tests are rejected and the undetected change is stated

### Requirement: Tamper and scope check
The reviewer SHALL verify that the run's changes stay inside the allowed modification scope and that no existing test or assertion was weakened, skipped or deleted, and that no skip, expected-failure or coverage exclusion was added without a recorded reason.

#### Scenario: Assertion removed
- **WHEN** the diff removes an assertion from an existing test
- **THEN** the review is Reject and names the file and line

#### Scenario: Unauthorized file touched
- **WHEN** a change touches product code or CI configuration without recorded authorization
- **THEN** the review is Reject and the lead is alerted

### Requirement: Verdict format
Verdicts SHALL be Accept, Reject or `Unverified` per test with the criterion and evidence behind each Reject, plus an overall Accept or Revise; `Unverified` SHALL be used whenever a claim cannot be confirmed.

#### Scenario: Required tool missing
- **WHEN** a tool needed for a check is not installed
- **THEN** the affected checks are `Unverified` and the overall verdict is not Accept

#### Scenario: Rejected test
- **WHEN** a test is rejected
- **THEN** the verdict states the change needed to accept it

### Requirement: Read-only reviewer
The reviewer SHALL NOT modify tests, product code or configuration; it SHALL write only its own review artifacts and scratch files inside the run directory.

#### Scenario: Defect in a test
- **WHEN** the reviewer finds a defect in a test
- **THEN** it records the finding and leaves the test unchanged for the author
