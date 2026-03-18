"""
Manages ACTIVE_CONTEXT.md — the file synced with MEMORY.md.
Hard limit of ~150 lines to fit in the system prompt.
"""

import shutil
from datetime import datetime
from pathlib import Path

from config import (
    ACTIVE_CONTEXT_PATH,
    MEMORY_DIR,
    MEMORY_MD_PATH,
    MAX_ACTIVE_CONTEXT_LINES,
)
from models import ActiveContext, SessionSummary, ProjectInfo, PendingTask


def load_active_context() -> ActiveContext:
    """Loads active context from the markdown file."""
    if not ACTIVE_CONTEXT_PATH.exists():
        return ActiveContext()

    text = ACTIVE_CONTEXT_PATH.read_text(encoding="utf-8")
    ctx = ActiveContext()

    # Simple parse by sections
    current_section = ""
    for line in text.splitlines():
        if line.startswith("# Active Context"):
            continue
        if line.startswith("## "):
            current_section = line[3:].strip().lower()
            continue

        stripped = line.strip()
        if not stripped or stripped.startswith("|---"):
            continue

        if current_section == "pending tasks":
            if stripped.startswith("- [ ]"):
                task_text = stripped[5:].strip()
                priority = "medium"
                if "(high)" in task_text.lower():
                    priority = "high"
                elif "(low)" in task_text.lower():
                    priority = "low"
                ctx.pending_tasks.append(PendingTask(
                    description=task_text,
                    priority=priority,
                ))
        elif current_section == "recent decisions":
            if stripped.startswith("- "):
                ctx.recent_decisions.append(stripped[2:])
        elif current_section == "active blockers":
            if stripped.startswith("- ") and stripped != "- None":
                ctx.active_blockers.append(stripped[2:])
        elif current_section == "established conventions":
            if stripped.startswith("- "):
                ctx.conventions.append(stripped[2:])
        elif current_section.startswith("last sessions"):
            if stripped.startswith("- "):
                ctx.recent_sessions.append(stripped[2:])

    return ctx


def update_active_context(ctx: ActiveContext, summary: SessionSummary) -> ActiveContext:
    """Merges a new session into the active context."""
    ctx.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
    ctx.total_sessions = summary.session_number

    # Add new decisions (prefix with session number)
    for d in summary.decisions:
        entry = f"[session-{summary.session_number:03d}] {d}"
        if entry not in ctx.recent_decisions:
            ctx.recent_decisions.append(entry)

    # Keep only the 15 most recent decisions
    ctx.recent_decisions = ctx.recent_decisions[-15:]

    # Update tasks: mark completed, add new ones
    completed_descriptions = {t.lower().strip() for t in summary.tasks_completed}
    ctx.pending_tasks = [
        t for t in ctx.pending_tasks
        if t.description.lower().strip() not in completed_descriptions
    ]

    for pt in summary.tasks_pending:
        if isinstance(pt, PendingTask):
            if not any(t.description == pt.description for t in ctx.pending_tasks):
                ctx.pending_tasks.append(pt)
        elif isinstance(pt, str):
            if not any(t.description == pt for t in ctx.pending_tasks):
                ctx.pending_tasks.append(PendingTask(
                    description=pt,
                    source_session=summary.session_number,
                    created_date=summary.date,
                ))

    # Update recent sessions
    session_entry = f"session-{summary.session_number:03d}: {', '.join(summary.topics[:3])}"
    ctx.recent_sessions.append(session_entry)
    ctx.recent_sessions = ctx.recent_sessions[-5:]

    # Add blockers if any
    for q in summary.open_questions:
        if q not in ctx.active_blockers:
            ctx.active_blockers.append(q)

    return ctx


def save_active_context(ctx: ActiveContext, projects: list[ProjectInfo] = None):
    """Saves ACTIVE_CONTEXT.md respecting line limits."""
    ACTIVE_CONTEXT_PATH.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [
        f"# Active Context — Updated at {now}",
        "",
    ]

    # Active projects
    if projects:
        lines.append("## Active Projects")
        lines.append("| Project | Status | Last Session | Next Action |")
        lines.append("|---------|--------|--------------|-------------|")
        for p in projects:
            session_ref = f"session-{p.last_session:03d}" if p.last_session else "—"
            action = p.next_actions[0] if p.next_actions else "—"
            lines.append(f"| {p.name} | {p.status} | {session_ref} | {action} |")
        lines.append("")

    # Pending tasks
    if ctx.pending_tasks:
        lines.append("## Pending Tasks")
        high = [t for t in ctx.pending_tasks if t.priority == "high"]
        medium = [t for t in ctx.pending_tasks if t.priority == "medium"]
        low = [t for t in ctx.pending_tasks if t.priority == "low"]

        if high:
            lines.append("### High Priority")
            for t in high:
                src = f" (since session-{t.source_session:03d})" if t.source_session else ""
                lines.append(f"- [ ] {t.description}{src}")
        if medium:
            lines.append("### Medium Priority")
            for t in medium:
                src = f" (since session-{t.source_session:03d})" if t.source_session else ""
                lines.append(f"- [ ] {t.description}{src}")
        if low:
            lines.append("### Low Priority")
            for t in low[:5]:  # Limit to save space
                lines.append(f"- [ ] {t.description}")
        lines.append("")

    # Recent decisions
    if ctx.recent_decisions:
        lines.append("## Recent Decisions")
        for d in ctx.recent_decisions[-10:]:
            lines.append(f"- {d}")
        lines.append("")

    # Blockers
    lines.append("## Active Blockers")
    if ctx.active_blockers:
        for b in ctx.active_blockers[:5]:
            lines.append(f"- {b}")
    else:
        lines.append("- None")
    lines.append("")

    # Conventions
    if ctx.conventions:
        lines.append("## Established Conventions")
        for c in ctx.conventions:
            lines.append(f"- {c}")
        lines.append("")

    # Last sessions
    if ctx.recent_sessions:
        lines.append("## Last Sessions")
        for s in ctx.recent_sessions:
            lines.append(f"- {s}")
        lines.append("")

    # Ensure line limit
    if len(lines) > MAX_ACTIVE_CONTEXT_LINES:
        lines = lines[:MAX_ACTIVE_CONTEXT_LINES - 1]
        lines.append("*[Context truncated — run `python context_manager.py maintain` to optimize]*")

    ACTIVE_CONTEXT_PATH.write_text("\n".join(lines), encoding="utf-8")


def sync_to_memory():
    """Copies ACTIVE_CONTEXT.md to MEMORY.md in Gemini's auto-memory directory."""
    if not ACTIVE_CONTEXT_PATH.exists():
        return

    MEMORY_DIR.mkdir(parents=True, exist_ok=True)

    # Read content and adapt for MEMORY.md
    content = ACTIVE_CONTEXT_PATH.read_text(encoding="utf-8")

    # Add reference header for the agent
    header = (
        "<!-- Auto-generated by context-agent. For details: "
        "python C:\\Users\\baokh\\skills\\context-agent\\scripts\\context_manager.py load -->\n\n"
    )

    MEMORY_MD_PATH.write_text(header + content, encoding="utf-8")


def check_drift() -> bool:
    """Checks if ACTIVE_CONTEXT.md and MEMORY.md are synced."""
    if not ACTIVE_CONTEXT_PATH.exists() or not MEMORY_MD_PATH.exists():
        return True  # Drift if either doesn't exist

    active = ACTIVE_CONTEXT_PATH.read_text(encoding="utf-8").strip()
    memory = MEMORY_MD_PATH.read_text(encoding="utf-8").strip()

    # MEMORY.md has extra header, so compare without it
    if "<!-- Auto-generated" in memory:
        memory = memory.split("-->", 1)[-1].strip()

    return active != memory
