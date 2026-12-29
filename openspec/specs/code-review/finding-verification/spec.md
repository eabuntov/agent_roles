# finding-verification Specification

## Purpose

The review's independent gate: a context that proposed none of the candidates re-derives each one against the code, applies a fixed acceptance gate, merges duplicates, calibrates priority and rejects what does not hold.

## Requirements

### Requirement: Independent re-derivation
For every candidate the verifier SHALL re-derive the claim from the code itself — the cited lines, the definitions it relies on, the trigger — and base its verdict on its own reading; a rationale stated in the candidate SHALL NOT lower a priority or excuse a check.

#### Scenario: Claimed crash
- **WHEN** a candidate claims an input crashes the code
- **THEN** the verifier traces or runs that input and records its own evidence

### Requirement: Fixed acceptance gate
A candidate SHALL be confirmed only when all eight hold — meaningful impact, discrete and actionable, rigour matching the codebase, introduced by the change, worth fixing, no unstated assumptions, provably affected code identified, not an intentional change — and every rejection SHALL name the criterion that failed or the candidate it duplicates.

#### Scenario: Pre-existing
- **WHEN** the cited problem exists unchanged in the base revision
- **THEN** the verdict is `Rejected` because the change did not introduce it

#### Scenario: Intentional behaviour
- **WHEN** a test or the stated intent shows the behaviour is deliberate
- **THEN** the verdict is `Rejected` because the change is intentional

#### Scenario: Personal preference
- **WHEN** a candidate rests on taste and no stated rule or defect supports it
- **THEN** the verdict is `Rejected` as not worth fixing

### Requirement: Proof for the highest priorities
A candidate proposed as `P0` or `P1` SHALL be confirmed only with a proof — a command, test or trace that demonstrates the failure — recorded with working directory, exit code and relevant output; without one it SHALL be `Unverified`, never `Confirmed`.

#### Scenario: No proof possible
- **WHEN** a proposed `P0` cannot be demonstrated or traced to a concrete failure
- **THEN** it is `Unverified` and the lead carries it to the human as a question

### Requirement: Deduplication
The verifier SHALL merge candidates that name the same location and the same defect or remedy into one finding, keep the clearest statement and record every merged identifier.

#### Scenario: Two lenses, one defect
- **WHEN** the correctness and design lenses both report the same swallowed exception
- **THEN** one finding remains and both identifiers are recorded

### Requirement: Priority calibration
The verifier SHALL set each confirmed finding's priority from the brief's definitions by impact, reserving `P0` for issues that hold regardless of input, and SHALL state the reason whenever it differs from the proposal.

#### Scenario: Overstated candidate
- **WHEN** a candidate proposed as `P0` depends on one specific input
- **THEN** the priority is lowered and the reason recorded

### Requirement: Fix check
The verifier SHALL check that each confirmed finding's suggested fix is correct and minimal; a wrong or over-reaching fix SHALL be replaced or the finding marked as needing one.

#### Scenario: Fix breaks another path
- **WHEN** the suggested fix would break a case the candidate did not consider
- **THEN** the finding is reported with the corrected fix or marked as needing one

### Requirement: Read-only proof
The verifier SHALL change nothing in the target; any proof needing modified code SHALL run on a copy in the run directory's scratch area, never in the working tree, the index or `HEAD`.

#### Scenario: Reproducing a failure
- **WHEN** reproducing a failure requires a temporary edit
- **THEN** the edit is made on a scratch copy and the target's fingerprint is unchanged

### Requirement: Verdict vocabulary
Verdicts SHALL be exactly `Confirmed`, `Rejected` or `Unverified`; an `Unverified` verdict SHALL name what is missing, and the record SHALL list every candidate with its verdict and evidence.

#### Scenario: Tool missing
- **WHEN** a proof needs a tool that is not installed
- **THEN** the candidate is `Unverified` and the missing tool is named

#### Scenario: Record complete
- **WHEN** the verifier finishes
- **THEN** every candidate appears exactly once in the record with a verdict
