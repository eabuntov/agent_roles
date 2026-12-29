# conventions-review Specification

## Purpose

Checks the change against the conventions the repository actually states and against comments and documentation the change makes wrong — never personal taste.

## Requirements

### Requirement: Stated conventions only
The conventions reviewer SHALL report a candidate only when a repository instruction file, style guide or linter configuration explicitly covers the changed code, citing the file and the smallest line range that supports the rule; it SHALL invent no rule and SHALL skip a rule the code explicitly waives.

#### Scenario: Rule cited
- **WHEN** a repository rule requires structured logging and the change writes to standard output
- **THEN** a candidate cites the rule's file and lines

#### Scenario: Preference only
- **WHEN** the reviewer would have written the code differently and no stated rule covers it
- **THEN** nothing is reported

#### Scenario: Explicit waiver
- **WHEN** the changed line carries a lint-ignore comment with a reason
- **THEN** the corresponding rule is not reported

### Requirement: Never what a linter reports
The conventions reviewer SHALL NOT report anything the brief's mechanical results already contain.

#### Scenario: Unused import
- **WHEN** a linter flags an unused import
- **THEN** it is not reported as a candidate

### Requirement: Comment and documentation accuracy
The conventions reviewer SHALL report comments, docstrings and documentation that the change makes wrong or misleading and public behaviour changes that leave documentation stale; absent documentation SHALL be reported only when a stated rule requires it.

#### Scenario: Stale docstring
- **WHEN** a changed function's docstring still describes its former return value
- **THEN** a candidate quotes the stale text

#### Scenario: Missing docstring
- **WHEN** a new public function has no docstring and no rule requires one
- **THEN** nothing is reported

### Requirement: Consistency without a rule
When the base revision states no rule that covers the changed code and the effort level is `Deep`, the conventions reviewer SHALL judge only by how the surrounding code does the same thing, and say in each candidate that it rests on the surrounding code rather than on a rule.

#### Scenario: Neighbouring pattern
- **WHEN** the change handles errors differently from every neighbouring module and no rule file exists
- **THEN** a candidate reports the inconsistency and states that no stated rule exists

### Requirement: Candidates and set-asides
Candidates SHALL follow the brief's format and the conventions reviewer SHALL list set-aside concerns with reasons; a change that breaks no stated rule SHALL be reported as zero candidates.

#### Scenario: Clean change
- **WHEN** the change follows every stated rule
- **THEN** the candidate file states zero candidates
