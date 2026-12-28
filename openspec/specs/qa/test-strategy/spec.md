# test-strategy Specification

## Purpose

Turns the change scope and its requirements into a risk-based, traceable test plan that tells the author what to test, at which level, against which oracle and how the result will be verified.

## Requirements

### Requirement: Risk-based plan
The plan SHALL be derived from the change scope, the requirements or specification in force (including specification scenarios when the project provides them) and a risk register scored by likelihood and impact, with items ordered by priority.

#### Scenario: Scenario in scope
- **WHEN** a requirement scenario falls inside the change scope
- **THEN** at least one plan item covers it

#### Scenario: Ordering
- **WHEN** two risks have different likelihood-times-impact scores
- **THEN** items for the higher score are ordered first

### Requirement: Traceability
Every plan item SHALL reference the requirement, scenario, risk or reported bug it covers, and every requirement in scope SHALL be covered by an item or listed as not tested with a reason.

#### Scenario: Untestable requirement
- **WHEN** a requirement in scope cannot be tested at any available level
- **THEN** the plan lists it as not tested with the reason

### Requirement: Test level and technique
Each item SHALL name its test level (unit, integration, API, end-to-end) and, where useful, a design technique (boundary, equivalence, decision table, state transition, property-based), preferring tests at a public interface over tests of internal helpers.

#### Scenario: Public interface available
- **WHEN** a behaviour is observable through a public interface
- **THEN** the item places its test at that interface

### Requirement: Oracle and access mode
Each item SHALL name its oracle (requirement text, documented contract, reported bug, stated risk hypothesis, or existing behaviour to preserve) and SHALL be black-box unless marked white-box with the technical reason.

#### Scenario: Default black-box
- **WHEN** an item's oracle is requirement text or a reported bug
- **THEN** the item is black-box and the author is not given the implementation

#### Scenario: Characterization
- **WHEN** an item only pins existing behaviour that no specification defines
- **THEN** the item is labelled characterization

### Requirement: Verification method
Each item SHALL state how its test is proven valid: catching (fails before the fix and passes after), hardening (fails under a mutation or sabotage no existing test detects), or a repeat-run count for determinism.

#### Scenario: Reported bug
- **WHEN** an item covers a reported bug
- **THEN** its verification method is catching, with the reported symptom as the expected failure

### Requirement: Coverage as a gap signal
Coverage and mutation results SHALL be used only to find untested behaviour; the plan SHALL NOT set coverage percentages as goals.

#### Scenario: High existing coverage
- **WHEN** the changed code already has high line coverage
- **THEN** the strategist checks assertion strength before treating the area as covered

### Requirement: Exclusions and suite health
The plan SHALL list what is out of scope and why, and SHALL account for existing flaky or quarantined tests and missing test infrastructure that affect the run.

#### Scenario: Quarantined test nearby
- **WHEN** a quarantined test covers the changed area
- **THEN** the plan notes it as a risk or proposes re-enabling it as an item

### Requirement: Plan artifact
The plan SHALL be written to the run directory before authoring, with every item carrying an id plus its reference, level, oracle, access mode and verification method, sized for one author dispatch.

#### Scenario: Plan delivered
- **WHEN** the plan is delivered
- **THEN** each item has all six fields filled or explicitly marked unknown
