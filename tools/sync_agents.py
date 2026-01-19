#!/usr/bin/env python3
"""
Sync agent skills and commands from canonical .agents/ directory to 
client-specific directories (.cursor/, .opencode/, .claude/).
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent
AGENTS_DIR = ROOT / ".agents"
CURSOR_DIR = ROOT / ".cursor" / "skills"
OPENCODE_DIR = ROOT / ".opencode" / "skills"
CLAUDE_DIR = ROOT / ".claude"

GENERATED_HEADER = "<!-- GENERATED: source={source} ; do not edit -->\n\n"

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

        # Sync to Claude (skills/context-unlimited.md)
        claude_skills_dest = CLAUDE_DIR / "skills" / f"{skill_name}.md"
        claude_skills_dest.parent.mkdir(parents=True, exist_ok=True)
        write_generated(src_file, claude_skills_dest)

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

def write_generated(src: Path, dest: Path):
    rel_src = src.relative_to(ROOT)
    content = src.read_text()
    new_content = GENERATED_HEADER.format(source=rel_src) + content
    
    if dest.exists() and dest.read_text() == new_content:
        return
    
    print(f"Updating {dest.relative_to(ROOT)}")
    dest.write_text(new_content)

if __name__ == "__main__":
    sync_skills()
    sync_commands()
    print("Agent sync complete.")
