# Server architecture and local walkthrough

Twinkly MCP accepts commands over HTTP and MCP. Twinkly Wall polls the
server, then renders the chosen card or text on the device.

1. The [Starlette server](../src/twinkly_mcp/server.py) validates the bearer key,
   then routes `POST /api/twinklysay` to `api_twinklysay`. The handler checks
   and normalizes the text before adding the command. The `twinklysay` MCP
   tool in the same file also adds display messages to the queue.
2. The [command queue](../src/twinkly_mcp/queue.py) assigns a command ID and
   stores the payload in memory. An HTTP success means the server queued the
   command. The queue is cleared by a server restart.
3. The server's `poll_commands` handler returns queued commands to a Wall
   client. The client can pass `after=<command_id>` on a later poll.
   [Twinkly Wall](https://github.com/peterbb148/twinkly-wall) owns the polling
   client, card rendering, and device output. See the [integration guide](INTEGRATION.md)
   for the API contract and the
   [Wall architecture guide](https://github.com/peterbb148/twinkly-wall/blob/main/docs/ARCHITECTURE.md)
   for the polling client and rendering path.

Propose API, authentication, queue, or MCP tool changes in this repository.
Propose changes to the polling client, card implementations, or display
behavior in Twinkly Wall.

## Run one command locally

From a clean checkout, use uv 0.13.1 and Python 3.11.17, as in CI.

```bash
uv python install 3.11.17
uv sync --locked --python 3.11.17
TWINKLY_API_KEY=local-smoke-test uv run --locked --python 3.11.17 \
  uvicorn twinkly_mcp.server:app --host 127.0.0.1 --port 8000
```

Open a second terminal and run these requests against that process.

```bash
curl --fail --silent --show-error http://127.0.0.1:8000/health
curl --fail --silent --show-error http://127.0.0.1:8000/api/twinklysay \
  -H 'Authorization: Bearer local-smoke-test' \
  -H 'Content-Type: application/json' \
  --data '{"text":"Hello from a local checkout"}'
curl --fail --silent --show-error http://127.0.0.1:8000/api/commands/poll \
  -H 'Authorization: Bearer local-smoke-test'
```

Expect a healthy status, a queued response with a command ID, and a poll
response with the same ID and the text payload. Add `?after=<command_id>` to
the poll URL using the returned ID. The next response has an empty
`commands` array if nothing else was queued.

Here Uvicorn runs the server and `curl` stands in for both the HTTP control
client and the Wall polling client. This exercises the server and its
in-memory queue without a deployed service, production credentials, or
physical hardware. Stop Uvicorn with Ctrl+C when finished.

To exercise the actual Wall daemon and terminal rendering, follow the
[Wall guide's loopback walkthrough](https://github.com/peterbb148/twinkly-wall/blob/main/docs/ARCHITECTURE.md#run-wall-against-a-local-twinkly-mcp-server).

To run the same command handoff in an automated test, use the
[HTTP round-trip test](../tests/test_compatibility.py).

```bash
uv run --locked --python 3.11.17 pytest \
  tests/test_compatibility.py::test_http_command_round_trip
```

For the full local checks and contribution workflow, see
[CONTRIBUTING.md](../CONTRIBUTING.md).
