# Toolchain reference (shared by all roles)

One command + one note per entry. Python entries verified against local `pytest --help`,
`coverage --help` and official docs; anything not confirmed is marked or omitted.
**Go entries are docs-verified only** (no Go toolchain on the writing machine): sources are
`pkg.go.dev/cmd/go`, `go.dev/doc/fuzz`, `golang/go` `testflag.go`, gremlins and gotestsum READMEs.

## Discovery

- `py -m pytest --collect-only -q` — list collected tests; surfaces collection/import errors early.
- Config files pytest recognises, first match wins: `pytest.ini`, `pyproject.toml` (only with `[tool.pytest.ini_options]`), `tox.ini`, `setup.cfg`.
- `py --version` — record the interpreter version with every run.

## Python: run, select, report

- `py -m pytest` — run the whole suite; record the directory it ran from.
- `py -m pytest tests/test_mod.py::test_name` — node id selects one test (exact, reproducible).
- `py -m pytest -k "expression"` — keyword selection (quoted; matches test names).
- `py -m pytest -m marker` — select by marker.
- `py -m pytest -x` — stop on first failure (fast sabotage/hardening probes).
- `py -m pytest -v` / `-q` — raise / lower verbosity.
- `py -m pytest --tb=short` — short tracebacks for evidence excerpts.
- `py -m pytest -ra` — one-line summary of every non-passing outcome.
- `py -m pytest --durations=10` — slowest tests; use when timing matters.
- Exit codes: `0` all passed, `1` failures, `2` interrupted, `3` internal error, `4` usage error, `5` **no tests collected** — 5 is not a pass.
- `py -m pytest --lf` — rerun only last failures; use to show a fix changed the outcome.

## Validity checks

### Catching (red → green)

- Run the single new test against current code expecting failure **for the oracle's reason**: `py -m pytest tests/test_mod.py::test_name -q` (exit `1`).
- After the behaviour is fixed by the responsible party, rerun expecting exit `0`; record both.
- A test that cannot be made to fail is `Unverified`; one that cannot run at all is `Fail` with the blocking reason — never a skip.

### Hardening (sabotage)

- Apply the smallest edit that breaks the behaviour, run the item's tests expecting failure, then revert: `git checkout -- <file>`; show `git diff` is empty afterwards; record all three commands.

### Repeat-run (determinism)

- `py -m pytest --count=N path -x` — repeat each test N times (pytest-repeat; optional plugin).
- Without the plugin, run the same single-test command N times and record pass/fail counts.

## Branch coverage

- `py -m pytest --cov=<pkg> --cov-branch --cov-report=term-missing` — branch coverage with missing lines (pytest-cov).
- Standalone: `py -m coverage run --branch -m pytest`, then `py -m coverage report -m`.
- Use results only to find untested behaviour; never set a coverage percentage as a goal.

## Mutation

- `py -m mutmut run` — mutation testing (mutmut 3 CLI; `mutmut show <mutant>` inspects one; the v2 command `results` no longer exists).
- `py -m mutmut junitxml` — machine-readable mutation report.

## Flakiness

- `py -m pytest --count=10 path -x` — repeat until first failure; record counts.
- With pytest-randomly installed, order is shuffled and the seed is printed at start; reproduce a suspect order with `py -m pytest --randomly-seed=<seed>` (or `--randomly-seed=last`); disable with `-p no:randomly`.
- A flaky verdict requires recorded counts: N runs, M failures, seeds used.

## Go equivalents (docs-verified only — see header)

- `go test ./...` — run the whole suite.
- `go test -count=1 ./...` — disable result caching; `-count=N` runs each test, benchmark and fuzz seed n times.
- `go test -run 'TestName'` — regexp selection over test names.
- `go test -shuffle=on -count=1 ./...` — random order; accepts `"on"`, `"off"` or an integer seed (reproduce with `-shuffle=<seed>`).
- `go test -race ./...` — race detector (supported on windows/amd64).
- `go test -fuzz=FuzzXxx -fuzztime=30s` — fuzz one target; seed corpus lives in `testdata/fuzz/<FuzzXxx>/`; failing inputs are written there and then run by every plain `go test`.
- `gremlins unleash` — mutation testing for Go; `--diff` limits to changed code; verdicts `KILLED`/`LIVED`/… per mutant.
- `gotestsum --junitfile out.xml ./...` — Go runs as JUnit XML.

## Windows caveats

- `python` may be the Microsoft Store stub that opens the Store instead of running; use the `py` launcher (`py -m pytest`).
- Tool scripts install to `...\Python\Python314\Scripts`, often not on PATH — prefer `py -m <tool>` over bare `coverage`/`mutmut`.
- Quote expressions with spaces (`-k "two words"`); record which shell was used — `%ERRORLEVEL%` (cmd) vs `$?` (Git Bash).
- pytest node ids always use `/`, regardless of platform.

## Machine-readable output

- `py -m pytest --junitxml=out.xml` — JUnit XML for pytest runs.
- `py -m coverage json` / `py -m coverage xml` — coverage as JSON/XML.
- `go test -json ./...` — JSON events per test (docs-verified only).
