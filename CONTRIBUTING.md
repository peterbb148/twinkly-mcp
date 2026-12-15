# Contributing to Twinkly MCP

This repository owns the MCP and HTTP APIs, command queue, and phone remote.
For cards, rendering, or device output, see the
[Twinkly Wall repository](https://github.com/peterbb148/twinkly-wall) and its
[contributor guide issue](https://github.com/peterbb148/twinkly-wall/issues/96).
For a server overview, see the [README](README.md) and [HTTP API](docs/API.md).

## Start with an issue

Search the [issue tracker](https://github.com/peterbb148/twinkly-mcp/issues).
Describe the problem, proposed outcome, and how to verify it. Agree on scope
with the maintainer before starting. The
[good first issue list](https://github.com/peterbb148/twinkly-mcp/labels/good%20first%20issue)
shows which issues are currently labelled for newcomers.

For security vulnerabilities, use the private channel in the
[security policy](SECURITY.md).

Our [code of conduct](CODE_OF_CONDUCT.md) applies in project spaces.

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

Start the server on the loopback interface with a throwaway key. This check
requires only your local server and a second terminal.

```bash
TWINKLY_API_KEY=local-smoke-test uv run --locked --python 3.11.17 \
  uvicorn twinkly_mcp.server:app --host 127.0.0.1 --port 8000
```

In the second terminal, check the public health endpoint, queue a message, and
read the queue as a Wall client would.

```bash
curl --fail --silent --show-error http://127.0.0.1:8000/health
curl --fail --silent --show-error http://127.0.0.1:8000/api/twinklysay \
  -H 'Authorization: Bearer local-smoke-test' \
  -H 'Content-Type: application/json' \
  --data '{"text":"Hello from a local checkout"}'
curl --fail --silent --show-error http://127.0.0.1:8000/api/commands/poll \
  -H 'Authorization: Bearer local-smoke-test'
```

Expect a healthy status, a queued response with a command ID, and a poll response
containing that command. This exercises the server and in-memory queue. Stop
Uvicorn with Ctrl+C when finished.

## Run the same checks as CI

```bash
uv run --locked --python 3.11.17 pytest --cov=twinkly_mcp --cov-branch \
  --cov-report=term-missing --cov-fail-under=81
uv run --locked --python 3.11.17 ruff check src/ tests/
uv run --locked --python 3.11.17 ruff format --check src/ tests/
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
2. GitHub may ask a maintainer to approve the first workflow run from your
   fork. The PR checks cover tests, lint, formatting, the dependency audit,
   CodeQL for Python and JavaScript/TypeScript, and dependency review.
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
