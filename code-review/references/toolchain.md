# Toolchain reference (shared by all roles)

One command + one note per entry. **Git entries were executed on the writing machine**
(git 2.45.1.windows.1, 2026-12-28) and each accepted; `git help -m <command>` documents
them (the man viewer is absent here — `git help -w <command>` opens the same manual).
**Non-git entries are docs-verified only** against official documentation on 2026-12-28;
none of the scanners is installed on the writing machine — treat every such result as
`Unverified` until run locally. Anything that could not be confirmed is marked.

## Scope

- `git status --porcelain` — machine-readable working-tree state; every untracked file shows as `??`.
- `git diff` — unstaged changes against the index.
- `git diff --cached` — staged changes (the index against `HEAD`); a working-tree review needs this plus `git diff`.
- `git merge-base <base> HEAD` — the fork point; diff from here, never from the branch tip of `<base>`.
- `git diff <base>...<head>` — three-dot form diffs from the merge base; two-dot diffs tip-to-tip and may include unrelated work.
- `git diff --stat` — per-file changed-line counts; the input for the diff cap and per-file coverage.
- `git diff -U<n>` — set `<n>` context lines (`-U3` default); more context helps trace a claim to its callers.
- `git ls-files --others --exclude-standard` — untracked files honouring `.gitignore`; part of a working-tree review.
- `git log --oneline <range>` — commit subjects for intent capture; add `--format=fuller` when authorship matters.

## Fingerprints (tree integrity)

- `git status --porcelain | git hash-object --stdin` — hash of the working-tree state.
- `git diff | git hash-object --stdin` — hash of the unstaged diff.
- `git diff --cached | git hash-object --stdin` — hash of the staged diff.
- The three hashes together are the tree fingerprint; compare byte-for-byte, taken before the first dispatch, after every return and at the end.

## Conventions from the base revision

- `git show <base>:<path>` — print a file as it exists in `<base>`; use it for `AGENTS.md`, `REVIEW.md`, `CONTRIBUTING.md`, style guides and linter configuration, never the working-tree copy the change could have edited.
- `git show <base>:<path> | git hash-object --stdin` — fingerprint a convention file if its integrity matters to the verdict.

## Python (docs-verified: docs.astral.sh/ruff, mypy.readthedocs.io)

- `py -m ruff check <paths>` — linter; path or directory arguments, `--select <rules>` narrows; configured via `ruff.toml`/`pyproject.toml`.
- `py -m mypy <files-or-package>` — static type checker; missing third-party stubs are reported with the `py -m pip install types-<pkg>` command to run.

## JavaScript / TypeScript (docs-verified: eslint.org, typescriptlang.org)

- `npx eslint <file|dir|glob>` — linter; quote globs (`npx eslint "lib/**"`) so the shell does not expand them; flat config in `eslint.config.js`.
- `npx tsc --noEmit` — full type check without emitting output files; requires a `tsconfig.json` to be meaningful.

## Go (docs-verified: pkg.go.dev/cmd/go, staticcheck.dev, golangci-lint.run)

- `go vet ./...` — reports likely mistakes in packages; `go test` already runs a subset of vet checks unless `-vet=off`.
- `staticcheck ./...` — the broader static analysis suite; accepts `go build` package patterns.
- `golangci-lint run` — runs the enabled linters on the current directory; configuration in `.golangci.yml`.

## Secrets scanners (docs-verified: github.com/gitleaks/gitleaks, Yelp/detect-secrets, trufflesecurity/trufflehog)

- `gitleaks dir -v <path>` — scan a directory outside git history; since v8.19.0 the old `gitleaks detect --no-git` form is deprecated (still works, hidden from `--help`).
- `detect-secrets scan <paths>` — scan files; `--all-files` includes non-git-tracked ones; pair with `--baseline <file>` to suppress known findings.
- `trufflehog filesystem <path> --results=verified` — only secrets whose credentials were verified live; the flag is `--results=verified`, **not** `--only-verified`.

## Dependency scanners (docs-verified: github.com/pypa/pip-audit, docs.npmjs.com, pkg.go.dev/golang.org/x/vuln)

- `pip-audit` (or `py -m pip_audit`) — audit the current environment; `-r requirements.txt` audits a file; exit `0` clean, `1` vulnerabilities found.
- `npm audit --audit-level=<level>` — registry report of known vulnerabilities; `--audit-level` sets the minimum level that fails the command, it does not filter output.
- `govulncheck ./...` — static analysis narrowing reports to vulnerabilities actually reachable from the code; `-test` includes test files.

## Running the repository's own tests

- `py -m pytest` — Python (locally verified in the `qa` plugin; see `qa/references/toolchain.md` for selection, exit codes and coverage forms).
- `npm test` — runs the project's own script from `package.json`; record the script it expands to.
- `go test ./...` — docs-verified in `qa/references/toolchain.md`; `-count=1` disables result caching.

## Windows caveats

- `python` may be the Microsoft Store stub; use the `py` launcher (`py -m ruff`, `py -m pytest`).
- Probe scripts that import the target's package generate `__pycache__` directories in the target — run probes with `py -B` (or `PYTHONDONTWRITEBYTECODE=1`) so the target's untracked set stays as found; if any appear, delete them before returning.
- `core.autocrlf=true` (this machine's setting) can make whole files appear modified from line-ending conversion alone; confirm with `git diff --ignore-cr-at-eol` (executed and accepted here) before treating such a diff as content.
- Git Bash paths: pass Windows-style paths (`C:\...`) to native tools, POSIX-style (`/c/...`) to shell built-ins; quote globs and expressions with spaces.
- Tools install to the interpreter's `Scripts` directory, often not on `PATH` — prefer `py -m <tool>` over bare commands.
