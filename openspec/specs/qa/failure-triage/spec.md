# failure-triage Specification

## Purpose

Turns every test failure and exploratory anomaly into an evidence-backed classification, a minimal reproducer and, where warranted, a bug report or quarantine proposal, without masking failures.

## Requirements

### Requirement: History comparison first
Before reasoning about cause, the triager SHALL compare the failing run with the most recent successful run of the same test (code difference, environment, logs) and cite what changed.

#### Scenario: Successful run available
- **WHEN** a previous successful run of the failing test is available
- **THEN** the triage record lists the differences between that run and the failing one

### Requirement: Classification with evidence
Every failure SHALL be classified as exactly one of product defect, test defect, flaky, environment, duplicate, not-a-bug or cannot-reproduce, with the evidence that supports the classification.

#### Scenario: One failure in ten runs
- **WHEN** a test fails in one of ten identical runs
- **THEN** it is classified flaky with the run counts recorded

#### Scenario: Insufficient evidence
- **WHEN** the available evidence supports no classification
- **THEN** the record states `Unverified` and lists the evidence that is missing

### Requirement: Reproduction and minimization
A suspected product defect SHALL be confirmed by a minimal reproducer (a failing test or script) that fails on the current code; the triager SHALL identify the last known good commit when the history allows it.

#### Scenario: Reproducer passes
- **WHEN** a reproducer cannot be made to fail
- **THEN** the classification is cannot-reproduce with a list of what was tried

### Requirement: Flakiness by measurement
Flakiness SHALL be decided by repeated runs with recorded counts and, where the tooling allows, randomized order with its seed; a test that first became unstable in the change that touched the code it covers SHALL be flagged as a possible product defect.

#### Scenario: Newly unstable after a change
- **WHEN** a test first becomes unstable in the same change that modified the code it covers
- **THEN** the triage record flags it for product investigation

### Requirement: No masking
The triager SHALL NOT add retries, flaky markers, expected-failure markers or skips to silence a failure, and MAY propose quarantine, which requires approval.

#### Scenario: Flaky verdict
- **WHEN** a test is classified flaky
- **THEN** the record contains a quarantine proposal with a reason, and the test is left unchanged

### Requirement: Bug report content
A bug report SHALL contain exact reproduction steps, inputs, verbatim error text, environment and versions, expected and actual behaviour, a proposed severity and priority, and the reproducer's location; observation SHALL be separated from diagnosis.

#### Scenario: Confirmed defect
- **WHEN** a defect is confirmed
- **THEN** a developer can reproduce it from the report alone

### Requirement: Independence and no outward filing
Triage SHALL be performed by a context that did not author the failing test, SHALL NOT modify tests or product code to make failures disappear, and SHALL keep defects inside the run directory unless a human authorizes filing.

#### Scenario: External tracker
- **WHEN** filing to an external tracker is appropriate
- **THEN** the triage record marks it as proposed and the lead requests authorization
