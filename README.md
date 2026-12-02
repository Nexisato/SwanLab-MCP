<div align="center">

# SwanLab MCP Server

[![][github-shield]][github-shield-link] &nbsp; [![][pypi-version-shield]][pypi-version-shield-link] &nbsp; [![][license-shield]][license-shield-link]

</div>

> A Model Context Protocol (MCP) server implementation for SwanLab via Skills over MCP, combining SwanLab-OpenAPI & FastMCP.

## Features

- **Skills over MCP**: Publishes `swanlab-skill` directly through `io.modelcontextprotocol/skills` (`skills/list`, `skills/get`, `resources/read`) with automatic fallback to standard MCP resources.
- **Universal Coding-Agent Compatibility**: Provides a single read-only tool `swanlab_skill_read` so clients that only discover MCP tools can progressively load `SKILL.md`, `references/*.md`, and `scripts/*.py` on demand.
- **Zero Auth Coupling**: Starts immediately without requiring `SWANLAB_API_KEY` or `.netrc`; agents execute `swanlab api ... --save` and helper scripts directly in the local shell.

## Quick Start

### MCP Client Configuration

```json
{
  "mcpServers": {
    "swanlab-mcp": {
      "command": "uvx",
      "args": ["--from", "swanlab-mcp", "swanlab_mcp", "--transport", "stdio"]
    }
  }
}
```

For Claude Code:

```bash
claude mcp add -- swanlab-mcp uvx --from swanlab-mcp swanlab_mcp --transport stdio
```

Install `swanlab` locally and authenticate once with `swanlab login` so your coding agent can run `swanlab api` queries in its shell.

### Development

```bash
uv sync --all-groups
uv run python scripts/sync_skills.py
uv run pytest
uv run ruff check .
```

### Running

```bash
uv run swanlab_mcp --transport stdio
uv run swanlab_mcp --version
```

## Exposed Surface

- **Skills over MCP**: `skill://swanlab-skill/SKILL.md` plus all bundled `references/` and `scripts/` files.
- **MCP Resources**: Standard `resources/list` and `resources/read` access to the bundled skill files.
- **Tool (`1`)**: `swanlab_skill_read(path="SKILL.md")` — progressively read any relative file inside `swanlab-skill`.

## License

MIT License

[license-shield]: https://img.shields.io/badge/license-MIT-e0e0e0?labelColor=black&style=flat-square "License"
[license-shield-link]: https://github.com/Nexisato/SwanLab-MCP/blob/main/LICENSE

[github-shield]: https://img.shields.io/badge/GitHub-black?logo=github&style=flat-square "GitHub"
[github-shield-link]: https://github.com/Nexisato/SwanLab-MCP

[pypi-version-shield]: https://img.shields.io/pypi/v/swanlab-mcp?color=c4f042&labelColor=black&style=flat-square "PyPI"
[pypi-version-shield-link]: https://pypi.org/project/swanlab-mcp/
