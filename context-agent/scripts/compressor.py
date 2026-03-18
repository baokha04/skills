"""
Intelligent compression and archiving of old sessions.
Keeps history lean without losing critical information.
"""

import shutil
from datetime import datetime
from pathlib import Path

from config import SESSIONS_DIR, ARCHIVE_DIR, ARCHIVE_AFTER_SESSIONS


def should_archive(session_number: int, current_session: int) -> bool:
    """Checks if a session should be archived."""
    return (current_session - session_number) > ARCHIVE_AFTER_SESSIONS


def archive_session(session_path: Path):
    """Moves session to archive/ with a compact summary."""
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    text = session_path.read_text(encoding="utf-8")
    compressed = _compress_session(text)

    archive_path = ARCHIVE_DIR / session_path.name
    archive_path.write_text(compressed, encoding="utf-8")

    session_path.unlink()


def _compress_session(text: str) -> str:
    """Compresses a session keeping only essential information."""
    lines = text.splitlines()
    compressed = []
    keep_sections = {
        "topics", "decisions", "pending tasks",
        "discoveries", "resolved errors", "conventions",
    }
    skip_sections = {
        "metrics", "modified files", "technical debt",
    }

    current_section = ""
    keeping = True

    for line in lines:
        # Always keep header
        if line.startswith("# Session"):
            compressed.append(line)
            compressed.append("")
            continue

        if line.startswith("## "):
            section_name = line[3:].strip().lower()
            if section_name in skip_sections:
                keeping = False
            elif section_name in keep_sections:
                keeping = True
                compressed.append(line)
            else:
                keeping = False
            current_section = section_name
            continue

        if keeping and line.strip():
            compressed.append(line)

    compressed.append("")
    compressed.append("*[Session archived — full details removed]*")
    return "\n".join(compressed)


def compress_archive():
    """Consolidates old files into ARCHIVE_YYYY.md."""
    if not ARCHIVE_DIR.exists():
        return

    year = datetime.now().strftime("%Y")
    archive_files = sorted(ARCHIVE_DIR.glob("session-*.md"))

    if len(archive_files) < 5:
        return  # Not worth consolidating with few files

    consolidated_path = ARCHIVE_DIR / f"ARCHIVE_{year}.md"
    consolidated_lines = [
        f"# Consolidated Archive — {year}",
        "",
    ]

    for af in archive_files:
        text = af.read_text(encoding="utf-8")
        # Extract only title and decisions
        session_header = ""
        decisions = []
        in_decisions = False

        for line in text.splitlines():
            if line.startswith("# Session"):
                session_header = line
            elif line.startswith("## Decisions"):
                in_decisions = True
            elif line.startswith("## "):
                in_decisions = False
            elif in_decisions and line.strip().startswith("- "):
                decisions.append(line.strip())

        if session_header:
            consolidated_lines.append(f"### {session_header.lstrip('#').strip()}")
            for d in decisions:
                consolidated_lines.append(f"  {d}")
            consolidated_lines.append("")

        af.unlink()

    consolidated_path.write_text("\n".join(consolidated_lines), encoding="utf-8")


def auto_maintain(current_session: int):
    """Executes automatic archiving and compression."""
    if not SESSIONS_DIR.exists():
        return

    # Archive old sessions
    for session_file in sorted(SESSIONS_DIR.glob("session-*.md")):
        try:
            num = int(session_file.stem.split("-")[1])
        except (IndexError, ValueError):
            continue

        if should_archive(num, current_session):
            archive_session(session_file)

    # Consolidate archive if necessary
    compress_archive()


def get_archive_summary() -> str:
    """Returns a summary of what is archived."""
    if not ARCHIVE_DIR.exists():
        return "No sessions archived."

    archive_files = list(ARCHIVE_DIR.glob("*.md"))
    if not archive_files:
        return "No sessions archived."

    lines = [f"Archived sessions: {len(archive_files)} file(s)"]
    for af in sorted(archive_files):
        lines.append(f"  - {af.name}")
    return "\n".join(lines)
