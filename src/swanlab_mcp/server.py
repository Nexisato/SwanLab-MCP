"""SwanLab MCP Server."""

from pathlib import Path
from typing import Annotated, Any, Dict, Optional

from fastmcp import FastMCP, Skill
from fastmcp.skills.provider import SkillCatalogProvider
from mcp.types import ToolAnnotations
from pydantic import Field

from .meta.info import get_server_name_with_version


def create_mcp_server(*, skill_dir: Optional[Path] = None) -> FastMCP:
    # Locate bundled swanlab-skill directory
    resolved_skill_dir = (skill_dir or Path(__file__).resolve().parent / "skills" / "swanlab-skill").resolve()
    if not (resolved_skill_dir / "SKILL.md").is_file():
        raise FileNotFoundError(
            f"Bundled swanlab-skill not found at '{resolved_skill_dir}'. Run `python scripts/sync_skills.py`."
        )

    # Initialize MCP server
    mcp = FastMCP(
        name=get_server_name_with_version(),
        instructions="""
        SwanLab MCP server delivering the official `swanlab-skill` via Skills over MCP.

        Load `swanlab-skill` via the MCP Skills extension or MCP resources, or call `swanlab_skill_read`
        starting with `SKILL.md` to progressively read references and helper scripts on demand.
        Execute SwanLab CLI queries (`swanlab api ...`) and tracking scripts directly in the local shell.
        """,
    )

    # Register bundled swanlab-skill via Skills over MCP and standard MCP resources
    skill = Skill.from_directory(resolved_skill_dir)
    mcp.add_provider(SkillCatalogProvider([skill]))

    # Fallback read tool for coding-agent clients that only discover MCP tools
    @mcp.tool(
        name="swanlab_skill_read",
        description=(
            "Read a file from the bundled `swanlab-skill` (default: `SKILL.md`) for progressive disclosure "
            "of SwanLab SDK, `swanlab api` CLI, concepts, analysis guides, and plotting scripts."
        ),
        annotations=ToolAnnotations(
            title="Read bundled swanlab-skill file",
            read_only_hint=True,
        ),
    )
    def read_skill_file(
        path: Annotated[
            str,
            Field(
                description=(
                    "Relative path inside `swanlab-skill` (e.g. 'SKILL.md', 'references/CLI_REFERENCE.md', "
                    "'references/SWANLAB_CONCEPTS.md', 'references/ANALYSIS_GUIDE.md', 'references/SDK_QUICKSTART.md')."
                )
            ),
        ] = "SKILL.md",
    ) -> Dict[str, Any]:
        # Lookup against skill.files whitelist prevents path traversal and matches SkillCatalogProvider verbatim
        normalized = path.strip().replace("\\", "/")
        available = sorted(skill.files)
        raw = skill.files.get(normalized)
        if raw is None:
            raise ValueError(f"Skill file '{path}' not found. Available files: {available}")
        return {
            "path": normalized,
            "available_files": available,
            "content": raw.decode("utf-8"),
        }

    return mcp
