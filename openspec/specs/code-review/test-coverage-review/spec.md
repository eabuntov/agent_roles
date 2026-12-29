# test-coverage-review Specification

## Purpose

Checks that each behaviour the change adds or alters is protected by a test that would fail if it broke, and hands deeper test validation to the QA plugin.

## Requirements

### Requirement: Behaviour-to-test mapping
The test coverage reviewer SHALL map every new or changed behaviour to the tests that exercise it and report behaviours with none; tests for unchanged code are out of scope.

#### Scenario: Untested error path
- **WHEN** the change adds an error path no test exercises
- **THEN** a candidate names the path and the test to add

### Requirement: Assertion strength
The test coverage reviewer SHALL judge whether each test of the change asserts its behaviour — output, state or side effect — rather than only running the code, and report tests that would still pass if the behaviour broke.

#### Scenario: Trivial assertion
- **WHEN** a new test only asserts that a result is not null
- **THEN** a candidate reports the missing assertion and what it should pin

### Requirement: Missing cases and hollow tests
The test coverage reviewer SHALL look for the negative, boundary and error cases of each changed behaviour and for fixtures or mocks that let a test pass regardless of the code.

#### Scenario: Boundary untested
- **WHEN** a changed threshold is tested above and below but not at the boundary
- **THEN** a candidate reports the missing boundary case

### Requirement: Weakened tests
The test coverage reviewer SHALL report tests or assertions the diff removes, skips or loosens and any skip or expected-failure marker added without a recorded reason, citing file and line.

#### Scenario: Assertion deleted
- **WHEN** the diff deletes an assertion from an existing test
- **THEN** a candidate cites the file and line

### Requirement: Boundary with QA
The test coverage reviewer SHALL NOT run mutation, red-to-green or repeat-run validity checks; when a test's validity is in doubt it SHALL recommend a QA run in its set-aside list.

#### Scenario: Validity in doubt
- **WHEN** a test appears to pass for the wrong reason
- **THEN** the set-aside list recommends a QA pipeline run instead of performing it
