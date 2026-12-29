# design-review Specification

## Purpose

Judges whether the change keeps the codebase easy to change — complexity, fit with existing structure, contracts, operability — by code health rather than taste.

## Requirements

### Requirement: Complexity and over-engineering
The design reviewer SHALL flag changed code that is more complex than its problem requires, abstractions built for a single use, and functionality added for needs that do not yet exist, naming the simpler alternative in each candidate.

#### Scenario: One-implementation abstraction
- **WHEN** the change introduces a configurable abstraction with exactly one implementation
- **THEN** a candidate names the simpler form that would suffice

### Requirement: Fit with existing structure
The design reviewer SHALL check the change against the codebase's layering, patterns and existing helpers and report duplicated logic that will drift, hidden coupling across module boundaries, and placement that contradicts the surrounding design.

#### Scenario: Existing helper re-implemented
- **WHEN** the change re-implements a helper the base revision already provides
- **THEN** a candidate names the existing helper and its location

#### Scenario: Invariant held by convention
- **WHEN** two pieces of code must stay in sync and nothing enforces it
- **THEN** a candidate reports the hidden coupling and what breaks when they diverge

### Requirement: Contract changes
The design reviewer SHALL examine changed public interfaces, data formats, configuration and persisted data for breaking changes without a migration and for contracts that are unclear or misleading.

#### Scenario: Breaking return shape
- **WHEN** a public function's return shape changes and no caller is migrated
- **THEN** a candidate reports the break and names the affected callers

### Requirement: Operability
The design reviewer SHALL check that new failure paths and states can be diagnosed in production — adequate logging, metrics or tracing, actionable error messages, no sensitive data in logs — and that rollout and rollback were considered where the change is risky.

#### Scenario: Silent failure path
- **WHEN** a new failure path neither raises nor logs
- **THEN** a candidate reports where the failure disappears

### Requirement: Code health, not taste
The design reviewer SHALL judge only by whether the change makes the codebase harder to change; a deliberate choice that is documented or protected by a test SHALL be set aside, and personal preference SHALL never be reported.

#### Scenario: Documented deliberate choice
- **WHEN** a design choice the reviewer would have made differently is documented as intentional and covered by a test
- **THEN** it is set aside with that reason

### Requirement: Candidates and set-asides
Candidates SHALL follow the brief's format and the design reviewer SHALL list set-aside concerns with reasons; a change that keeps code health SHALL be reported as zero candidates.

#### Scenario: Clean change
- **WHEN** the change neither adds complexity nor coupling
- **THEN** the candidate file states zero candidates
