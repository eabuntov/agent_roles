# test-authoring Specification

## Purpose

Turns accepted plan items into tests that fail for the right reason, with evidence another agent can re-run, without weakening the existing suite.

## Requirements

### Requirement: Plan-driven authoring
The author SHALL write tests only for the plan items named in the dispatch and SHALL tag each test with its plan item id.

#### Scenario: Three items dispatched
- **WHEN** a dispatch names three items
- **THEN** tests exist for those items only and each test names its item id

### Requirement: Oracle-faithful expectations
Expected values SHALL come from the item's oracle, never from observed output; when the implementation disagrees with the oracle, the author SHALL record a candidate defect instead of encoding the observed behaviour, unless the item is labelled characterization.

#### Scenario: Contract says 8
- **WHEN** the implementation returns 7 and the documented contract says 8
- **THEN** the test asserts 8 and a candidate defect is recorded

#### Scenario: Characterization item
- **WHEN** an item is labelled characterization
- **THEN** its test is labelled as pinning current behaviour

### Requirement: Black-box authoring
For a black-box item the author SHALL derive the first version of its test from the oracle alone and SHALL record in the evidence if it read the implementation afterwards.

#### Scenario: Black-box item
- **WHEN** an item is black-box
- **THEN** the first version of its test is written without reading the implementation

### Requirement: Validity evidence
For every new or changed test the author SHALL record the check the item's verification method requires, with command, working directory, exit code and relevant output; a temporary mutation or sabotage SHALL be reverted and its revert shown.

#### Scenario: Catching item
- **WHEN** an item is catching
- **THEN** the evidence shows the test failing before the fix for the expected reason and passing after

#### Scenario: Cannot be made to fail
- **WHEN** a test cannot be made to fail
- **THEN** it is reported `Unverified` and not delivered as valid

#### Scenario: Cannot run
- **WHEN** a new test cannot be executed because of a missing dependency or environment
- **THEN** it is reported `Fail` with the blocking reason and is not skipped

### Requirement: Repair before regenerate
A test that fails to run SHALL first be repaired from its earliest error (collection, import, syntax, then assertions) rather than regenerated.

#### Scenario: Collection error
- **WHEN** a new test fails at collection
- **THEN** the author fixes the collection error before changing the test's logic

### Requirement: Test properties
Tests SHALL be deterministic, isolated from other tests and global state, focused on one behaviour, named for that behaviour, and use the smallest test double that suffices, following the repository's test conventions; a test SHALL assert on the behaviour through observable output, not on printed text.

#### Scenario: Dependency replaced
- **WHEN** a dependency must be replaced
- **THEN** it is patched where the code under test looks it up, preferring a real lightweight implementation over a mock

### Requirement: No weakening of the suite
The author SHALL NOT delete, skip, loosen or special-case an existing test or assertion to make the suite pass, and SHALL NOT add exit-code or runner hooks that force a pass; a necessary change to an existing test SHALL be proposed in the evidence with its reason.

#### Scenario: Existing test contradicts new behaviour
- **WHEN** an existing test fails because the behaviour legitimately changed
- **THEN** the author records the proposed change and reason for the reviewer instead of applying it

### Requirement: Whole-suite run
After authoring, the author SHALL run the affected test suite, not only the new tests, and SHALL report every failure and error that appeared.

#### Scenario: Unrelated failure
- **WHEN** an unrelated test fails during the run
- **THEN** the evidence lists it although the new tests pass

### Requirement: Authoring evidence
The author SHALL write evidence per plan item: files changed, commands run, validity results, durations, open questions and candidate defects, each item ending `Pass`, `Fail` or `Unverified`.

#### Scenario: Authoring completes
- **WHEN** authoring completes
- **THEN** each dispatched item has an evidence entry with its status
