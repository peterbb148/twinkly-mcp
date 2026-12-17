# Contributing to Twinkly MCP

This repository owns the MCP and HTTP APIs, command queue, and phone remote.
For cards, rendering, or device output, see the
[Twinkly Wall repository](https://github.com/peterbb148/twinkly-wall) and its
[contributor guide](https://github.com/peterbb148/twinkly-wall/blob/main/CONTRIBUTING.md).
For a server overview, see the [README](README.md) and [HTTP API](docs/API.md).

## Start with an issue

Search the [issue tracker](https://github.com/peterbb148/twinkly-mcp/issues).
If there’s no matching issue, open one with the problem and expected outcome.
For bugs, include the version, environment, and steps to reproduce. Discuss
larger changes with the maintainer before starting.

If this is your first contribution, browse
[open starter issues](https://github.com/peterbb148/twinkly-mcp/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
for small tasks with local verification steps. You can also browse
[open help wanted issues](https://github.com/peterbb148/twinkly-mcp/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
for other opportunities.

For security vulnerabilities, use the private channel in the
[security policy](SECURITY.md).

## Set up your fork

Fork the repository on GitHub, then replace `YOUR_GITHUB_LOGIN` below.

```bash
git clone git@github.com:YOUR_GITHUB_LOGIN/twinkly-mcp.git
cd twinkly-mcp
git remote add upstream git@github.com:peterbb148/twinkly-mcp.git
git fetch upstream master
git switch -c 36-example-change upstream/master
```

Use the number of your own issue in the branch name. Install uv 0.13.1,
the version pinned in CI, then install Python 3.11.17 and the locked dependencies.

```bash
uv python install 3.11.17
uv sync --locked --python 3.11.17
```

## Run a local smoke check

Follow the [server architecture and local walkthrough](docs/ARCHITECTURE.md)
to start the service, submit a command, and poll the queue with a local test key.

## Run the same checks as CI

```bash
uv run --locked --python 3.11.17 pytest --cov=twinkly_mcp --cov-branch \
  --cov-report=term-missing --cov-fail-under=81
uv run --locked --python 3.11.17 ruff check src/ tests/ scripts/
uv run --locked --python 3.11.17 ruff format --check src/ tests/ scripts/
audit_file=$(mktemp)
uv export --locked --all-groups --no-emit-project --format requirements-txt \
  --output-file "$audit_file"
uv run --locked --python 3.11.17 pip-audit --no-deps --disable-pip \
  --requirement "$audit_file"
rm -f "$audit_file"
```

Follow the existing Python style and Ruff configuration. Add focused tests for
behavior changes and update the affected docs. For dependency changes, commit the
lockfile and any changed declarations in `pyproject.toml`. Include required
attribution and confirm redistribution rights for third-party material.

## Submit a pull request

Push to your fork and open a PR against `master`. Summarize the change and
include the checks you ran, their results, and any known limitations. Link any
related issue or Wall PR. Use `Closes #36` with the applicable issue number when
the PR completes it. Redact credentials and private configuration from any
logs or screenshots.

GitHub requires maintainer approval before running workflows from external
forks. Before merge, the branch must be current, all four required checks must
pass, and review conversations must be resolved. The checks are **check**,
**Dependency review**, **CodeQL (python)**, and **CodeQL (javascript-typescript)**.

Contributor PRs need one code-owner approval. New commits dismiss stale
approvals. The maintainer can use a PR-only exception for code-owner approval on
their own PRs.
