# Contributing to Twinkly MCP

This repository owns the MCP and HTTP APIs, command queue, and phone remote.
For cards, rendering, or device output, see the
[Twinkly Wall repository](https://github.com/peterbb148/twinkly-wall) and its
[contributor guide](https://github.com/peterbb148/twinkly-wall/blob/main/CONTRIBUTING.md).
For a server overview, see the [README](README.md) and [HTTP API](docs/API.md).

## Start with an issue

Search the [issue tracker](https://github.com/peterbb148/twinkly-mcp/issues).
Describe the problem, proposed outcome, and how to verify it. Agree on scope
with the maintainer before starting.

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

1. Push to your fork and open a draft PR against `peterbb148/twinkly-mcp:master`.
   Use `Closes #36` with your own issue number when the PR completes the issue.
   Describe the change and include the actual checks you ran and their results.
2. GitHub requires maintainer approval for workflow runs from external forks,
   including forks owned by returning contributors. The PR checks cover tests,
   lint, formatting, the dependency audit, CodeQL for Python and
   JavaScript/TypeScript, and dependency review.
3. Mark the same PR ready for review once the agreed work is complete and checks
   pass. Push review fixes to the same branch and resolve review conversations.
4. Keep the branch current with `master` and ask the maintainer to review the
   final revision. Contributor PRs need one code-owner approval. New commits
   dismiss stale approvals, so request a fresh review after pushing changes.

All changes to `master` go through a PR. The branch must be current, all four
required checks must pass, and review conversations must be resolved. The
maintainer can use a PR-only exception for code-owner approval on their own
changes. The checks, branch freshness, and conversation requirements apply to
those PRs as well.
