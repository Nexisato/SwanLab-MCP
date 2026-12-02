"""End-to-end tests for the Skills over MCP server and stdio transport."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError
from fastmcp.skills.client import SkillsClientExtension

import swanlab_mcp
from swanlab_mcp.server import create_mcp_server

EXPECTED_SKILL_FILES = {
    "SKILL.md",
    "references/ANALYSIS_GUIDE.md",
    "references/CLI_REFERENCE.md",
    "references/SDK_QUICKSTART.md",
    "references/SWANLAB_CONCEPTS.md",
    "scripts/plot_metrics.py",
    "scripts/runs_benchmark.py",
}


async def test_skills_over_mcp_sep_2640_and_resources() -> None:
    server = create_mcp_server()

    async with Client(server, extensions=[SkillsClientExtension()]) as client:
        skills = await client.list_skills()
        assert len(skills) == 1
        skill_meta = skills[0]
        assert skill_meta.uri == "skill://swanlab-skill/SKILL.md"
        assert skill_meta.frontmatter.root["name"] == "swanlab-skill"

        fetched = await client.get_skill(skill_meta.uri)
        assert fetched.frontmatter.root["name"] == "swanlab-skill"

        loaded = await client.read_skill(skill_meta.uri)
        assert set(loaded.files.keys()) == EXPECTED_SKILL_FILES

    async with Client(server) as plain_client:
        resources = await plain_client.list_resources()
        resource_uris = [str(r.uri) for r in resources]
        skill_md_uris = [u for u in resource_uris if u.endswith("SKILL.md")]
        assert skill_md_uris, f"Expected SKILL.md exposed as standard resource, got {resource_uris}"

        contents = await plain_client.read_resource(skill_md_uris[0])
        assert any("SwanLab Skill" in getattr(block, "text", "") for block in contents)


async def test_fallback_read_tool_progressive_disclosure_and_path_safety() -> None:
    server = create_mcp_server()

    async with Client(server) as client:
        tools = await client.list_tools()
        assert [t.name for t in tools] == ["swanlab_skill_read"]

        default_res = await client.call_tool("swanlab_skill_read", {})
        parsed_default = json.loads(default_res.content[0].text)
        assert parsed_default["path"] == "SKILL.md"
        assert set(parsed_default["available_files"]) == EXPECTED_SKILL_FILES
        assert "# SwanLab Skill" in parsed_default["content"]

        ref_res = await client.call_tool("swanlab_skill_read", {"path": "references/CLI_REFERENCE.md"})
        parsed_ref = json.loads(ref_res.content[0].text)
        assert parsed_ref["path"] == "references/CLI_REFERENCE.md"
        assert "swanlab api" in parsed_ref["content"]

        with pytest.raises(ToolError, match="not found"):
            await client.call_tool("swanlab_skill_read", {"path": "../server.py"})

        with pytest.raises(ToolError, match="not found"):
            await client.call_tool("swanlab_skill_read", {"path": "/etc/passwd"})

        with pytest.raises(ToolError, match="not found"):
            await client.call_tool("swanlab_skill_read", {"path": "references/MISSING.md"})


def test_package_version_matches_bundled_skill_version() -> None:
    """The package version must track the bundled skill version so a single bump releases both."""
    skill_md = Path(swanlab_mcp.__file__).resolve().parent / "skills" / "swanlab-skill" / "SKILL.md"
    frontmatter = skill_md.read_text(encoding="utf-8").split("---")[1]
    match = re.search(r'^  version:\s*"([^"]+)"\s*$', frontmatter, re.MULTILINE)
    assert match is not None, "Expected exactly one metadata.version in SKILL.md frontmatter"
    assert match.group(1) == swanlab_mcp.__version__, (
        f"Bundled swanlab-skill is v{match.group(1)} but swanlab-mcp is v{swanlab_mcp.__version__}; bump them together"
    )


def test_stdio_handshake_works_without_swanlab_credentials(tmp_path: Path) -> None:
    """Spawn CLI over stdio in an isolated home without SwanLab credentials and verify clean JSON-RPC stdout."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("SWANLAB_")}
    env["HOME"] = str(tmp_path)
    env["USERPROFILE"] = str(tmp_path)

    proc = subprocess.Popen(
        [sys.executable, "-m", "swanlab_mcp", "--transport", "stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        env=env,
    )
    assert proc.stdin is not None
    assert proc.stdout is not None
    try:
        init_req = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "pytest-stdio-check", "version": "0.1.0"},
            },
        }
        proc.stdin.write(json.dumps(init_req) + "\n")
        proc.stdin.flush()
        first_line = proc.stdout.readline()
        assert first_line.strip(), "Expected JSON-RPC initialize response on stdout"
        resp = json.loads(first_line)
        assert resp["id"] == 1
        assert "result" in resp
        caps = resp["result"]["capabilities"]
        assert "resources" in caps
        assert "tools" in caps
    finally:
        proc.terminate()
        proc.wait(timeout=10)
