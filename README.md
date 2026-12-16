# Twinkly MCP

MCP server and HTTP API for remote control of a Twinkly LED wall. Deployed on
Render, controlled via Claude Desktop or other MCP clients.
[Twinkly Wall](https://github.com/peterbb148/twinkly-wall) runs on the display
device and handles card rendering.

- [Run the server locally](docs/ARCHITECTURE.md#run-one-command-locally)
- [Contribute to the server](CONTRIBUTING.md)

## Architecture

```
Claude Desktop ──MCP──▶ Render (twinkly-mcp) ◀──HTTP poll── Raspberry Pi
```

See the [server architecture and local walkthrough](docs/ARCHITECTURE.md)
for a command trace and a test you can run without hardware.

## MCP Tools

- `list_cards()` lists available card IDs.
- `run_card(card_id)` queues a display card.
- `twinklysay(text, color?)` queues a text message with an optional color.

See the [Twinkly MCP skill](.agents/skills/twinkly-mcp/SKILL.md) for client setup
and examples.

## HTTP API (for Raspberry Pi)

- `GET /api/commands/poll?after=<last_id>` - Poll for new commands
- `GET /health` - Health check

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the issue and fork workflow, a
hardware-free local smoke check, and the checks required before review.

## Security

Report vulnerabilities privately through GitHub. See the [security policy](SECURITY.md).

## Development

```bash
# Install the committed dependency versions, including development tools
uv sync --locked

# Run locally
TWINKLY_API_KEY=local-dev-key uv run --locked uvicorn twinkly_mcp.server:app \
  --host 127.0.0.1 --reload

# Run tests
uv run --locked pytest --cov=twinkly_mcp --cov-branch --cov-report=term-missing --cov-fail-under=81
uv run --locked ruff check src/ tests/ scripts/
uv run --locked ruff format --check src/ tests/ scripts/
```

Python 3.11 is selected by `.python-version`. Use UV for dependency changes:
`uv add PACKAGE`, `uv add --dev PACKAGE`, and `uv remove PACKAGE`. Commit both
`pyproject.toml` and `uv.lock`. To refresh versions within the declared constraints,
run `uv lock --upgrade`, then run the checks above.

To audit the locked production and development dependencies:

```bash
uv export --locked --all-groups --no-emit-project --format requirements-txt --output-file /tmp/twinkly-mcp-audit.txt
uv run --locked pip-audit --no-deps --disable-pip --requirement /tmp/twinkly-mcp-audit.txt
```

CI runs these checks on pull requests and pushes to `master`, and weekly to catch
new advisories. If the scheduled audit fails, use the audit commands above to
reproduce it, check the reported fixed versions, and open an issue linking the
failed run. For a targeted lockfile fix, use `uv lock --upgrade-package PACKAGE`
and rerun the tests and audit before opening a PR.

Dependabot checks UV dependencies and GitHub Actions weekly. The
[configuration](.github/dependabot.yml) groups Python minor and patch version
updates, keeps Actions updates separate, and uses GitHub's default limit of five
open version-update PRs per ecosystem.

GitHub Dependabot alerts and security updates are enabled separately in the
repository settings. The weekly locked CI audit runs independently of those
settings. For update failures, check the relevant Dependabot run and reproduce a
dependency audit failure with the locked commands above. Keep alert details
private where appropriate.

Automated PRs follow the same review and CI rules as other changes. Check that
Python changes keep the UV lockfile consistent. GitHub requires actions to be
pinned to a full-length commit SHA.

When the repository is public, GitHub Actions also runs CodeQL on the Python and
JavaScript source and reviews dependency changes on pull requests.

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TWINKLY_API_KEY` | Yes | Nonblank bearer key required at startup |
| `PORT` | No | Port to bind (default: 8000) |

## Phone remote

Scan a fixed QR URL to open a static phone remote with approved presets.
See the [remote configuration and verification guide](docs/REMOTE.md).

## Deployment

The Render blueprint is `render.yaml`; the repository's default branch is `master`.
Render auto-deployment follows the branch configured for the service. Set
`TWINKLY_API_KEY` as a secret in the Render dashboard before deploying. The server
fails startup if the key is missing or blank.

Render detects the committed `uv.lock` and provides UV natively. The blueprint
pins UV 0.13.1 and Python 3.11.17, installs production dependencies with
`uv sync --locked --no-dev`, and starts Uvicorn with `uv run --locked --no-sync`.
The lockfile is the single dependency source for development, CI, and deployment;
there is no separate `requirements.txt`.

Existing Render services must have the blueprint changes applied (or the build,
start, and version settings updated in the dashboard). Merging this file alone
does not verify the settings of an existing service. After deploying, verify
`/health` and an authenticated MCP tool call followed by Raspberry Pi polling.

## License

[MIT](LICENSE)
