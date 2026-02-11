#!/usr/bin/env python3
"""
Sync agent skills and commands from canonical .agents/ directory to
client-specific directories (.cursor/, .opencode/, .claude/, .gemini/).
"""
from pathlib import Path

ROOT = Path(__file__).parent.parent
AGENTS_DIR = ROOT / ".agents"
CURSOR_DIR = ROOT / ".cursor" / "skills"
OPENCODE_DIR = ROOT / ".opencode" / "skills"
CLAUDE_DIR = ROOT / ".claude"
GEMINI_DIR = ROOT / ".gemini"

# YAML comment (# ...): ignored by parsers per YAML 1.2 (yaml.org/spec); same in Jekyll, GitHub Docs, Hugo frontmatter.
# Agent Skills (agentskills.io) and Cursor (cursor.com/docs/context/skills): frontmatter at char 0 required; comments allowed.
GENERATED_FRONTMATTER_COMMENT = "# GENERATED: source={source} ; do not edit\n"
# Fallback for files without frontmatter (e.g. some command .md).
GENERATED_HEADER_HTML = "<!-- GENERATED: source={source} ; do not edit -->\n\n"


def _inject_generated_header(content: str, source: str) -> str:
    """Inject generated marker so frontmatter stays at char 0 and all major agent frameworks parse correctly."""
    if not content.startswith("---"):
        return GENERATED_HEADER_HTML.format(source=source) + content
    # Insert YAML comment line immediately after opening --- so file stays valid YAML and frontmatter at char 0.
    after_open = 4  # past "---\n"
    comment_line = GENERATED_FRONTMATTER_COMMENT.format(source=source)
    return content[:after_open] + comment_line + content[after_open:]


def sync_skills():
    skills_src = AGENTS_DIR / "skills"
    if not skills_src.exists():
        print(f"No skills found in {skills_src}")
        return

    for skill_dir in skills_src.iterdir():
        if not skill_dir.is_dir():
            continue
        
        skill_name = skill_dir.name
        src_file = skill_dir / "SKILL.md"
        if not src_file.exists():
            continue

        # Sync to Cursor
        cursor_dest = CURSOR_DIR / skill_name / "SKILL.md"
        cursor_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(src_file, cursor_dest)

        # Sync to OpenCode
        opencode_dest = OPENCODE_DIR / skill_name / "SKILL.md"
        opencode_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(src_file, opencode_dest)

        # Sync to Claude (skills/<name>.md)
        claude_skills_dest = CLAUDE_DIR / "skills" / f"{skill_name}.md"
        claude_skills_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(src_file, claude_skills_dest)

        # Sync to Gemini (skills/<name>/SKILL.md)
        gemini_skill_dest = GEMINI_DIR / "skills" / skill_name / "SKILL.md"
        gemini_skill_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(src_file, gemini_skill_dest)


def sync_commands():
    commands_src = AGENTS_DIR / "commands"
    if not commands_src.exists():
        print(f"No commands found in {commands_src}")
        return

    for cmd_file in commands_src.glob("*.md"):
        # Sync to Claude commands
        claude_dest = CLAUDE_DIR / "commands" / cmd_file.name
        claude_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(cmd_file, claude_dest)

    for cmd_file in commands_src.glob("*.toml"):
        # Sync to Gemini commands
        gemini_dest = GEMINI_DIR / "commands" / cmd_file.name
        gemini_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(cmd_file, gemini_dest)

def write_generated(src: Path, dest: Path):
    rel_src = src.relative_to(ROOT)
    content = src.read_text()
    if dest.suffix == ".toml":
        new_content = f"# GENERATED: source={rel_src} ; do not edit\n\n" + content
    else:
        new_content = _inject_generated_header(content, str(rel_src))

    if dest.exists() and dest.read_text() == new_content:
        return

    print(f"Updating {dest.relative_to(ROOT)}")
    dest.write_text(new_content)

if __name__ == "__main__":
    sync_skills()
    sync_commands()
    print("Agent sync complete.")
