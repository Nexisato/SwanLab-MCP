<div align="center">

<a href="https://swanlab.cn/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="public/SWANLAB_LOGO_DARK.svg" />
    <source media="(prefers-color-scheme: light)" srcset="public/SWANLAB_LOGO.svg" />
    <img src="public/SWANLAB_LOGO.svg" alt="SwanLab" width="360" />
  </picture>
</a>

<h1><a href="https://github.com/Nexisato/SwanLab-MCP">SwanLab MCP Server</a></h1>

> 让你的 AI 编程助手会写 SwanLab 训练记录代码，也会查实验数据。

[![SwanLab 官网](https://img.shields.io/badge/SwanLab-官网-C21E31?labelColor=black&style=flat-square)](https://swanlab.cn/)
[![SwanLab Docs](https://img.shields.io/badge/SwanLab-官方文档-c4f042?labelColor=black&style=flat-square)](https://docs.swanlab.cn)
[![PyPI](https://img.shields.io/pypi/v/swanlab-mcp?color=4b8bbe&labelColor=black&style=flat-square)](https://pypi.org/project/swanlab-mcp/)
[![Skill Version](https://img.shields.io/badge/Skill-v0.3.2-7c3aed?labelColor=black&style=flat-square)](https://github.com/SwanHubX/SwanLab-Skill)
[![License](https://img.shields.io/badge/License-MIT-d4a017?labelColor=black&style=flat-square)](LICENSE)

[English](README.md) · [快速开始](#快速开始) · [它能做什么](#它能做什么) · [内置内容](#内置内容) · [本地开发](#本地开发)

</div>

---

SwanLab MCP Server 把官方的 [`swanlab-skill`](https://github.com/SwanHubX/SwanLab-Skill) 交给 AI 编程助手（Claude Code、Codex 等）。助手读完这份指引，就能帮你写训练记录代码，或者在你终端里执行 `swanlab api` 查实验数据。

查询走的是你自己机器上的 `swanlab` 命令，用的是你自己的登录状态，所以能看到什么、能查到什么，和你手动操作完全一致。服务端本身不需要任何密钥，装上就能用。

## 快速开始

如果你正在使用 Claude Code、Codex 等 coding agent，直接将下面这段话发给它即可自动完成安装：

```text
Fetch the installation guide and follow it: https://raw.githubusercontent.com/Nexisato/SwanLab-MCP/main/README.md
```

手动安装也很简单。

### 1. 安装并登录

```bash
pip install swanlab
swanlab login          # 粘贴 https://swanlab.cn 上的 API Key
```

只需要做一次，之后服务端和助手都复用它。

### 2. 接入 MCP

Claude Code：

```bash
claude mcp add -- swanlab-mcp uvx --from swanlab-mcp swanlab_mcp --transport stdio
```

Codex：

```bash
codex mcp add swanlab-mcp -- uvx --from swanlab-mcp swanlab_mcp --transport stdio
```

Codex 会把它写进 `~/.codex/config.toml`，等价于手动加一段：

```toml
[mcp_servers.swanlab-mcp]
command = "uvx"
args = ["--from", "swanlab-mcp", "swanlab_mcp", "--transport", "stdio"]
```

其他客户端在配置里加上：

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

> `uvx` 会在首次运行时从 PyPI 自动拉取 `swanlab-mcp`，无需提前安装。若希望安装到当前环境，可执行 `pip install swanlab-mcp`，并把上面的 `uvx --from swanlab-mcp` 换成 `swanlab_mcp`；`swanlab_mcp --version` 可用于确认安装结果。

### 3. 直接提问

```text
画一下 username/project/run1 的 loss 曲线，再和 run2、run3 对比。
```

## 它能做什么

| 你想要                 | 助手会做什么                                                          |
| ---------------------- | --------------------------------------------------------------------- |
| 给训练加实验记录       | 按 `swanlab.init` / `log` / `finish` 写代码，含图片、音频、文本记录   |
| 看某个实验跑成什么样   | 执行 `swanlab api` 查指标、日志、摘要、媒体                           |
| 找出符合条件的实验     | 按 config 或 summary 条件筛选                                         |
| 画图、对比多个实验     | 运行内置绘图脚本，出折线图和跨实验排名                                |

## 内置内容

`swanlab-skill` 随服务端一起分发，连上就能读，不需要另外安装：

- **`SKILL.md`** —— 入口说明，告诉助手当前任务该读哪一篇
- **`references/`** —— SDK 怎么用、CLI 怎么用、数据模型与术语、实验对比与报告写法
- **`scripts/`** —— 单个实验的折线图、多个实验的对比排名

两个绘图脚本要求先 `swanlab login`，环境里还需要 `matplotlib` 和 `numpy`。

## 本地开发

```bash
uv sync --all-groups
uv run pytest
uv run ruff check .
uv run swanlab_mcp --version
```

Skill 内容从上游仓库复制后提交，所以每次更新都能在 diff 里看到：

```bash
git clone https://github.com/SwanHubX/SwanLab-Skill ../SwanLab-Skill
make sync-skills
```

## 许可证

[MIT License](LICENSE) © 2026 Emotion Machine (Beijing) Technology Co., Ltd.
