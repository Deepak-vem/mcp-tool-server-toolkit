# MCP Tool Server Toolkit

[![CI](https://github.com/Deepak-vem/mcp-tool-server-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/Deepak-vem/mcp-tool-server-toolkit/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![No API keys](https://img.shields.io/badge/API%20keys-not%20required-brightgreen.svg)](#quick-start)

Register typed tools, validate JSON-style inputs, and dispatch Model Context Protocol style tool calls with structured errors.

Built by **Deepak Vemula** (AI/ML · Generative AI · Agentic AI Engineer) as a production-style portfolio project. The core is intentionally dependency-light: anyone can clone it and run the demo, CLI, HTTP API and full test suite on Windows, macOS or Linux **without API keys, secrets, or paid services**.

![Terminal preview](docs/assets/overview.svg)

## Why this exists
- Prototype MCP tool contracts before connecting an LLM host
- Contract-test tool schemas and error behaviour in CI
- Expose internal utilities to agents behind a validated boundary

## Features
- Typed tool registry with JSON-Schema-style input definitions
- Strict validation: required fields, types, unknown tools, boolean/number separation
- Structured success/error envelopes for every call
- JSON-RPC-style tools/list and tools/call request handling
- Built-in calculator and text-statistics tools
- CLI, stdlib HTTP API, Docker, structured logging, no API keys

## Architecture
```mermaid
flowchart LR
    N0["LLM host / client"] --> N1
    N1["JSON-RPC request"] --> N2
    N2["Schema validation"] --> N3
    N3["Tool registry"] --> N4
    N4["Handler"] --> N5
    N5["Structured result"]
```

Layered design: a pure, deterministic **core** (`src/mcp_toolkit/core.py`), a validated **service layer** (`service.py`), and thin adapters for **CLI** (`cli.py`) and **HTTP** (`api.py`, stdlib only). Configuration (`config.py`) and structured JSON logging (`logging_config.py`) are shared by every entry point. See [docs/architecture.md](docs/architecture.md) and [docs/api.md](docs/api.md).

## Quick start

### Windows (PowerShell)
```powershell
git clone https://github.com/Deepak-vem/mcp-tool-server-toolkit.git
Set-Location mcp-tool-server-toolkit
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
mcp-tool-server-toolkit demo
python -m unittest discover -s tests -v
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Activation is optional: `py -3 demo.py` also works.

### macOS / Linux
```bash
git clone https://github.com/Deepak-vem/mcp-tool-server-toolkit.git
cd mcp-tool-server-toolkit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
mcp-tool-server-toolkit demo
python -m unittest discover -s tests -v
```
On Debian/Ubuntu, if `venv` is unavailable: `sudo apt install python3-venv`, then repeat.

## CLI usage
```bash
mcp-tool-server-toolkit health                                   # service health (JSON)
mcp-tool-server-toolkit demo                                     # built-in sample payload
mcp-tool-server-toolkit run --input examples/sample_input.json   # run your own JSON payload
mcp-tool-server-toolkit run --input examples/sample_input.json --output result.json
mcp-tool-server-toolkit serve --host 127.0.0.1 --port 8000       # HTTP API server
python -m mcp_toolkit health                          # module entry point (same CLI)
```

## HTTP API
Start the server with `mcp-tool-server-toolkit serve --port 8000`, then:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/api/run \
  -H "Content-Type: application/json" \
  --data @examples/sample_input.json
```

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Liveness + service name/version |
| `/api/info` | GET | Service metadata and endpoint list |
| `/api/run` | POST | Run a JSON payload (see `examples/sample_input.json`) |

Errors are structured JSON with proper status codes (`400` validation/invalid JSON, `404` unknown route, `413` payload too large). Full contract: [docs/api.md](docs/api.md).

## Docker
```bash
docker build -t mcp-tool-server-toolkit .
docker run --rm -p 8000:8000 mcp-tool-server-toolkit
# or
docker compose up --build
curl http://127.0.0.1:8000/health
```
The image runs as a non-root user and includes a healthcheck.

## Configuration
Defaults can be overridden by a JSON config file (`serve --config config.json`) or environment variables (see [.env.example](.env.example)):

| Setting | Environment variable | Default |
|---|---|---|
| Host | `MCP_TOOL_SERVER_TOOLKIT_HOST` | `127.0.0.1` |
| Port | `MCP_TOOL_SERVER_TOOLKIT_PORT` | `8000` |
| Log level | `MCP_TOOL_SERVER_TOOLKIT_LOG_LEVEL` | `INFO` |
| Max payload bytes | `MCP_TOOL_SERVER_TOOLKIT_MAX_PAYLOAD_BYTES` | `1000000` |

## Examples & sample data
- [`examples/sample_input.json`](examples/sample_input.json) — ready-to-run payload for CLI and API
- [`examples/README.md`](examples/README.md) — how to adapt the sample to your data

## Testing & CI
```bash
python -m unittest discover -s tests -v
```
GitHub Actions runs the demo, CLI smoke test and full test suite on **Windows, macOS and Linux** with Python **3.10, 3.11 and 3.12**, plus a Docker image build, on every push and pull request. See [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Project structure
```text
mcp-tool-server-toolkit/
├── src/mcp_toolkit/
│   ├── core.py            # pure domain logic
│   ├── service.py         # validated service layer
│   ├── cli.py             # command-line interface
│   ├── api.py             # stdlib HTTP API
│   ├── config.py          # env/JSON configuration
│   └── logging_config.py  # structured JSON logging
├── examples/              # sample payload + guide
├── docs/                  # architecture, API contract, assets
├── tests/                 # unit + CLI + HTTP integration tests
├── Dockerfile / docker-compose.yml
├── .github/workflows/ci.yml
└── pyproject.toml
```

## Design decisions
- **Deterministic core, provider adapters at the edge** — behaviour is reproducible and unit-testable without network calls; swap in LLM/vector/cloud providers behind the service layer.
- **Stdlib-first** — zero runtime dependencies means clone-and-run works everywhere; optional extras are declared in `pyproject.toml`.
- **Structured errors and logs** — validation failures, HTTP errors and JSON log lines are machine-readable for real operations.
- **No secrets or fabricated metrics** — sample data is illustrative and clearly labelled.

## Roadmap
- Provider adapters (LLM, vector DB, cloud) behind the existing service interface
- OpenAPI/FastAPI adapter option for typed schemas and auth
- Persistence and queue-backed async execution examples
- Benchmarks and load-test scripts

## GitHub topics
`mcp`, `model-context-protocol`, `tool-calling`, `agentic-ai`, `python`, `api-design`

## Contributing & security
See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Changes are tracked in [CHANGELOG.md](CHANGELOG.md).

## License
MIT. See [LICENSE](LICENSE).
