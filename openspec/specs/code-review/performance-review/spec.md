# performance-review Specification

## Purpose

Finds the costs a change adds that will hurt under realistic load — algorithmic complexity, repeated I/O, unbounded growth — and requires a stated trigger for each.

## Requirements

### Requirement: Realistic trigger required
The performance reviewer SHALL report a candidate only with the data size, call frequency or growth pattern under which the cost hurts; micro-optimisations and loops over fixed small collections SHALL be set aside.

#### Scenario: Fixed-cardinality loop
- **WHEN** a loop that resembles a per-item query iterates a constant three-element list
- **THEN** it is not reported

#### Scenario: Per-item query in a list endpoint
- **WHEN** a list operation runs one query per returned item
- **THEN** a candidate states the per-request cost and how it grows with the data

### Requirement: Cost categories
The performance reviewer SHALL examine the algorithmic complexity of new loops and searches, repeated or blocking I/O, memory use and unbounded growth, lock contention and serialisation, and database access paths and indexes the change affects.

#### Scenario: Unindexed filter
- **WHEN** a new query filters on an unindexed column of a table that grows with use
- **THEN** a candidate names the table, the column and the growth pattern

### Requirement: Defects belong to correctness
The performance reviewer SHALL leave behaviour that is simply wrong to the correctness lens and report only costs that working code imposes.

#### Scenario: Infinite loop
- **WHEN** a new loop never terminates
- **THEN** it is set aside as a correctness defect rather than reported as slow

### Requirement: Measurement or labelled estimate
The performance reviewer SHALL measure the cost when a cheap measurement exists — a benchmark, profile or data size already in the repository — and otherwise label the figure as an estimate.

#### Scenario: Benchmark available
- **WHEN** the repository has a benchmark covering the changed path
- **THEN** the candidate cites its result or marks the claim `Unverified` with the reason
