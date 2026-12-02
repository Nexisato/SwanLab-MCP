<div align="center">

# SwanLab MCP Server

[![][github-shield]][github-shield-link] &nbsp; [![][pypi-version-shield]][pypi-version-shield-link] &nbsp; [![][license-shield]][license-shield-link]

</div>

> 基于 FastMCP 4.2 与 Skills over MCP 构建的轻量级 SwanLab MCP 服务端。

## 功能特性

- **Skills over MCP**：通过 `io.modelcontextprotocol/skills` 扩展直接分发 `swanlab-skill`（`skills/list`、`skills/get`、`resources/read`），同时向下兼容标准 MCP 资源读取。
- **全终端客户端兼容**：提供单个只读工具 `swanlab_skill_read`，使仅支持发现 MCP 工具的客户端也能从 `SKILL.md` 起步，按需渐进式读取 `references/` 与 `scripts/` 文件。
- **零鉴权启动耦合**：服务端本身仅依赖 `fastmcp`，无需配置 `SWANLAB_API_KEY` 即可启动；Agent 读完指引后通过本机终端直接执行 `swanlab api ... --save` 与绘图脚本。

## 快速开始

### MCP 客户端配置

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

Claude Code 配置命令：

```bash
claude mcp add -- swanlab-mcp uvx --from swanlab-mcp swanlab_mcp --transport stdio
```

在本机安装 `swanlab` 并执行一次 `swanlab login`，即可配合 Coding Agent 直接运行 `swanlab api` 查询实验数据。

### 本地开发与测试

```bash
uv sync --all-groups
uv run python scripts/sync_skills.py
uv run pytest
uv run ruff check .
```

### 运行

```bash
uv run swanlab_mcp --transport stdio
uv run swanlab_mcp --version
```

## 对外能力

- **Skills over MCP**：`skill://swanlab-skill/SKILL.md` 及配套 `references/`、`scripts/` 文件。
- **MCP Resources**：标准 `resources/list` 与 `resources/read` 接口访问同一份 Skill 文件。
- **工具（1 个）**：`swanlab_skill_read(path="SKILL.md")` — 按相对路径渐进式读取 `swanlab-skill` 中的指定文件。

## 许可证

MIT License

[license-shield]: https://img.shields.io/badge/license-MIT-e0e0e0?labelColor=black&style=flat-square "License"
[license-shield-link]: https://github.com/Nexisato/SwanLab-MCP/blob/main/LICENSE

[github-shield]: https://img.shields.io/badge/GitHub-black?logo=github&style=flat-square "GitHub"
[github-shield-link]: https://github.com/Nexisato/SwanLab-MCP

[pypi-version-shield]: https://img.shields.io/pypi/v/swanlab-mcp?color=c4f042&labelColor=black&style=flat-square "PyPI"
[pypi-version-shield-link]: https://pypi.org/project/swanlab-mcp/
