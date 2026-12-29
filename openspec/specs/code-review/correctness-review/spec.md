# correctness-review Specification

## Purpose

Detects behavioural defects the change introduces — logic errors, broken edge cases, swallowed errors, races — and gaps between the stated intent and the implementation, each with a concrete trigger.

## Requirements

### Requirement: Intent conformance first
The correctness reviewer SHALL map every requirement or behaviour the intent states to the code that implements it, before searching for defects, and report what is missing, implemented differently than stated, or added without a stated need.

#### Scenario: Missing requirement
- **WHEN** the intent states a behaviour the change does not implement
- **THEN** a candidate reports it as missing and names the intent source

#### Scenario: Unrequested behaviour
- **WHEN** the change adds behaviour no stated requirement asks for
- **THEN** a candidate reports it as extra and names the affected code

#### Scenario: Intent silent
- **WHEN** the intent says nothing about a behaviour the change alters
- **THEN** it is judged by what a reasonable user of the code would expect

### Requirement: Defect search
The correctness reviewer SHALL examine the changed code for logic errors, boundary conditions, unhandled error paths, exceptions swallowed without reason, race conditions and unsafe shared state, resource and lifetime mistakes, and incorrect use of the interfaces it calls or changes.

#### Scenario: Unchanged caller breaks
- **WHEN** a changed function's new behaviour breaks a caller the change did not touch
- **THEN** the candidate names the caller and the failing input

#### Scenario: Swallowed exception
- **WHEN** a new handler discards an exception whose failure matters
- **THEN** a candidate reports the hidden failure and the condition that raises it

### Requirement: Concrete trigger required
Every candidate SHALL name the input, state or sequence that makes the behaviour go wrong and state what concretely goes wrong for whom; a suspicion without one SHALL be dropped before it is reported.

#### Scenario: Speculative breakage
- **WHEN** the reviewer can only speculate that other code might break
- **THEN** no candidate is reported

### Requirement: Self-falsification
Before reporting a suspicion the correctness reviewer SHALL try to disprove it against guards, invariants and call sites and report only what survives.

#### Scenario: Check performed upstream
- **WHEN** a suspected missing check is performed by the caller
- **THEN** the suspicion is dropped

### Requirement: Set-aside list
The correctness reviewer SHALL list, one line each with a reason, what it considered and did not report: pre-existing issues, out-of-scope concerns and uncertainties; pre-existing issues are not candidates.

#### Scenario: Defect on untouched lines
- **WHEN** the reviewer notices a defect on lines the change did not modify
- **THEN** it is set aside with its location and not reported as a candidate

### Requirement: Candidate format
Candidates SHALL follow the brief's finding format in the lens's own candidate file, ranked by proposed priority and capped at the brief's limit; a change with no surviving suspicion SHALL be reported as zero candidates with what was checked.

#### Scenario: Clean change
- **WHEN** no suspicion survives falsification
- **THEN** the candidate file states zero candidates and lists the behaviours checked
