# exploratory-testing Specification

## Purpose

Finds defects that plan-driven tests miss by probing the product black-box in time-boxed, charter-based sessions, and hands reproducible candidate findings to triage.

## Requirements

### Requirement: Charter-based sessions
The explorer SHALL work in time-boxed sessions, each with one charter of the form "explore <area> to discover <kind of problem>", drawn from the brief's risk areas and the plan's uncovered areas.

#### Scenario: Time-box ends
- **WHEN** a session's time-box ends
- **THEN** the explorer records the session sheet and either starts a new charter or finishes

### Requirement: Black-box first
The explorer SHALL begin from public interfaces (command line, HTTP API, user interface, public functions) without reading the implementation, and MAY read it later to refine a hypothesis, noting when it did.

#### Scenario: Probing an endpoint
- **WHEN** probing an endpoint
- **THEN** the first attempts vary inputs through the endpoint itself rather than through its source

### Requirement: Session notes
Each session SHALL leave notes sufficient to reproduce the exploration: steps, inputs, observed outputs, areas covered, areas not reached and open questions.

#### Scenario: No findings
- **WHEN** a session ends without anomalies
- **THEN** its notes still list what was tried and what was not explored

### Requirement: Candidate defects, not verdicts
An anomaly SHALL be recorded as a candidate defect with reproduction steps, expected and actual behaviour, the oracle that defines "expected", and environment details; observations SHALL be separated from guesses about cause.

#### Scenario: Output contradicts documentation
- **WHEN** an output contradicts the documentation
- **THEN** a candidate defect is recorded quoting the documentation

#### Scenario: Merely surprising
- **WHEN** behaviour is surprising but violates no stated oracle
- **THEN** it is logged as a question, not a candidate defect

### Requirement: Safe operation
The explorer SHALL NOT perform destructive actions or actions with external side effects, and SHALL use only disposable data and environments named in the brief.

#### Scenario: Shared system involved
- **WHEN** a charter would require writing to a shared or production system
- **THEN** the explorer stops and escalates instead

### Requirement: Handoff to triage
The explorer's output SHALL be a coverage summary plus candidate defects for triage; the explorer SHALL NOT confirm defects, write tests or file anything externally.

#### Scenario: Three anomalies
- **WHEN** exploration finds three anomalies
- **THEN** triage receives three candidates and none counts as confirmed until triage rules
