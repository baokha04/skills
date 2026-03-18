"""
Loads context at the beginning of a new session.
Generates briefings of different levels of detail.
"""

from pathlib import Path

from config import SESSIONS_DIR, MAX_RECENT_SESSIONS
from models import SessionSummary
from active_context import load_active_context, ACTIVE_CONTEXT_PATH
from project_registry import load_registry, PROJECT_REGISTRY_PATH
from compressor import get_archive_summary


def generate_briefing() -> str:
    """Generates a full briefing for session start."""
    sections = []

    # 1. Header
    sections.append("# Context Briefing")
    sections.append("")

    # 2. Active context
    ctx = load_active_context()
    if ctx.recent_sessions:
        sections.append(f"**Total registered sessions:** {ctx.total_sessions}")
        sections.append("")

    # 3. Active projects
    projects = load_registry()
    active_projects = [p for p in projects if p.status == "active"]
    if active_projects:
        sections.append("## Active Projects")
        for p in active_projects:
            session_ref = f"session-{p.last_session:03d}" if p.last_session else "—"
            actions = "; ".join(p.next_actions) if p.next_actions else "none defined"
            sections.append(f"- **{p.name}** ({p.status}) — last: {session_ref} — next: {actions}")
        sections.append("")

    # 4. High priority pending tasks
    high_tasks = [t for t in ctx.pending_tasks if t.priority == "high"]
    if high_tasks:
        sections.append("## Pending Tasks (High Priority)")
        for t in high_tasks:
            src = f" (since session-{t.source_session:03d})" if t.source_session else ""
            sections.append(f"- {t.description}{src}")
        sections.append("")

    # 5. All other pending tasks
    other_tasks = [t for t in ctx.pending_tasks if t.priority != "high"]
    if other_tasks:
        sections.append("## Other Pending Tasks")
        for t in other_tasks[:10]:
            sections.append(f"- [{t.priority}] {t.description}")
        sections.append("")

    # 6. Blockers
    if ctx.active_blockers:
        sections.append("## Active Blockers")
        for b in ctx.active_blockers:
            sections.append(f"- {b}")
        sections.append("")

    # 7. Recent decisions
    if ctx.recent_decisions:
        sections.append("## Recent Decisions")
        for d in ctx.recent_decisions[-10:]:
            sections.append(f"- {d}")
        sections.append("")

    # 8. Conventions
    if ctx.conventions:
        sections.append("## Project Conventions")
        for c in ctx.conventions:
            sections.append(f"- {c}")
        sections.append("")

    # 9. Recent sessions (summary)
    recent_files = _get_recent_session_files(MAX_RECENT_SESSIONS)
    if recent_files:
        sections.append("## Recent Sessions Summary")
        for sf in recent_files:
            snippet = _get_session_snippet(sf)
            sections.append(snippet)
        sections.append("")

    # 10. Archive
    archive_info = get_archive_summary()
    if "No" not in archive_info:
        sections.append("## Archive")
        sections.append(archive_info)
        sections.append("")

    return "\n".join(sections)


def get_quick_status() -> str:
    """Short version: projects + critical pending tasks."""
    lines = ["## Quick Status", ""]

    projects = load_registry()
    active = [p for p in projects if p.status == "active"]
    if active:
        lines.append("**Projects:** " + ", ".join(p.name for p in active))

    ctx = load_active_context()
    high = [t for t in ctx.pending_tasks if t.priority == "high"]
    if high:
        lines.append(f"**Critical pending tasks:** {len(high)}")
        for t in high[:3]:
            lines.append(f"  - {t.description}")

    total_pending = len(ctx.pending_tasks)
    if total_pending:
        lines.append(f"**Total pending tasks:** {total_pending}")

    if ctx.active_blockers:
        lines.append(f"**Blockers:** {len(ctx.active_blockers)}")

    if ctx.recent_sessions:
        lines.append(f"**Last session:** {ctx.recent_sessions[-1]}")

    return "\n".join(lines)


def _get_recent_session_files(n: int) -> list[Path]:
    """Returns the N most recent session files."""
    if not SESSIONS_DIR.exists():
        return []
    files = sorted(SESSIONS_DIR.glob("session-*.md"), reverse=True)
    return files[:n]


def _get_session_snippet(session_path: Path) -> str:
    """Extracts a short summary from a session file."""
    text = session_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Extract header and topics
    header = ""
    topics = []
    in_topics = False

    for line in lines:
        if line.startswith("# Session"):
            header = line.lstrip("#").strip()
        elif line.startswith("## Topics"):
            in_topics = True
        elif line.startswith("## ") and in_topics:
            break
        elif in_topics and line.strip().startswith("- "):
            topics.append(line.strip()[2:])

    topic_str = "; ".join(topics[:3]) if topics else "no registered topics"
    return f"- **{header}**: {topic_str}"
