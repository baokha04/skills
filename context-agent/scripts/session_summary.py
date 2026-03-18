"""
Structured session summary generator.
Analyzes messages and generates session-NNN.md.
"""

import re
from datetime import datetime
from pathlib import Path

from config import (
    SESSIONS_DIR,
    DECISION_MARKERS,
    PENDING_MARKERS,
)
from models import SessionSummary, PendingTask, SessionEntry


def get_next_session_number() -> int:
    """Returns the next available session number."""
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    existing = list(SESSIONS_DIR.glob("session-*.md"))
    if not existing:
        return 1
    numbers = []
    for f in existing:
        try:
            num = int(f.stem.split("-")[1])
            numbers.append(num)
        except (IndexError, ValueError):
            continue
    return max(numbers) + 1 if numbers else 1


def generate_summary(
    entries: list[SessionEntry],
    session_number: int,
    metadata: dict,
) -> SessionSummary:
    """Generates a structured summary from session entries."""
    user_messages = [e.content for e in entries if e.role == "user" and e.content.strip()]
    assistant_messages = [e.content for e in entries if e.role == "assistant" and e.content.strip()]
    all_messages = user_messages + assistant_messages
    all_tool_calls = []
    all_files_modified = []

    for e in entries:
        all_tool_calls.extend(e.tool_calls)
        all_files_modified.extend(e.files_modified)

    # Deduplicate files
    seen_files = set()
    unique_files = []
    for f in all_files_modified:
        if f["path"] not in seen_files:
            seen_files.add(f["path"])
            unique_files.append(f)

    # Extract date
    date_str = ""
    start_time = metadata.get("start_time", "")
    if start_time:
        try:
            dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
            date_str = dt.strftime("%Y-%m-%d")
        except ValueError:
            date_str = datetime.now().strftime("%Y-%m-%d")
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")

    summary = SessionSummary(
        session_number=session_number,
        session_id=metadata.get("session_id", ""),
        slug=metadata.get("slug", ""),
        date=date_str,
        start_time=start_time,
        end_time=metadata.get("end_time", ""),
        duration_minutes=metadata.get("duration_minutes", 0),
        model=metadata.get("model", ""),
        total_input_tokens=metadata.get("total_input_tokens", 0),
        total_output_tokens=metadata.get("total_output_tokens", 0),
        total_cache_tokens=metadata.get("total_cache_tokens", 0),
        message_count=metadata.get("message_count", 0),
        tool_call_count=metadata.get("tool_call_count", 0),
        files_modified=unique_files,
    )

    # Extract topics from user messages
    summary.topics = _extract_topics(user_messages)

    # Extract decisions
    summary.decisions = _extract_decisions(all_messages)

    # Extract tasks
    summary.tasks_completed = _extract_completed_tasks(all_messages)
    summary.tasks_pending = _extract_pending_tasks(all_messages, session_number, date_str)

    # Extract errors
    summary.errors_resolved = _extract_errors(assistant_messages)

    # Extract findings
    summary.key_findings = _extract_findings(assistant_messages)

    return summary


def _extract_topics(user_messages: list[str]) -> list[str]:
    """Identifies main topics from user messages."""
    topics = []
    for msg in user_messages:
        # Clean up very long messages
        msg_clean = msg[:500] if len(msg) > 500 else msg
        # Take the first significant sentence as a topic
        sentences = re.split(r'[.!?\n]', msg_clean)
        for s in sentences:
            s = s.strip()
            if len(s) > 10 and len(s) < 200:
                topics.append(s)
                break

    # Deduplicate and limit
    seen = set()
    unique = []
    for t in topics:
        t_lower = t.lower()
        if t_lower not in seen:
            seen.add(t_lower)
            unique.append(t)

    return unique[:10]


def _extract_decisions(messages: list[str]) -> list[str]:
    """Finds decisions in messages."""
    decisions = []
    for msg in messages:
        for line in msg.split("\n"):
            line_lower = line.lower().strip()
            for marker in DECISION_MARKERS:
                if marker in line_lower:
                    clean = line.strip()
                    if 15 < len(clean) < 300:
                        decisions.append(clean)
                    break
    return list(dict.fromkeys(decisions))[:10]  # Deduplicate, max 10


def _extract_completed_tasks(messages: list[str]) -> list[str]:
    """Finds completed tasks in messages using [x] markers."""
    completed = []
    for msg in messages:
        # Ignore very long messages
        if len(msg) > 5000:
            continue
        for line in msg.split("\n"):
            stripped = line.strip()
            # Checked box — clear sign of a completed task
            m = re.match(r"- \[x\]\s+(.+)", stripped, re.IGNORECASE)
            if m:
                task = m.group(1).strip()
                if len(task) > 5:
                    completed.append(task)
    return list(dict.fromkeys(completed))[:15]


def _extract_pending_tasks(
    messages: list[str],
    session_number: int,
    date: str,
) -> list[PendingTask]:
    """Finds pending tasks. Focuses on unchecked boxes in user messages."""
    tasks = []
    for msg in messages:
        # Ignore very long messages (likely tool results, not conversation)
        if len(msg) > 5000:
            continue

        for line in msg.split("\n"):
            stripped = line.strip()

            # Unchecked box — clear sign of a task
            m = re.match(r"- \[ \]\s+(.+)", stripped)
            if m:
                desc = m.group(1).strip()
                # Filter out descriptions that look like code/documentation
                if 10 < len(desc) < 200 and not desc.startswith("`") and not desc.startswith("-"):
                    tasks.append(PendingTask(
                        description=desc,
                        source_session=session_number,
                        created_date=date,
                    ))

    # Deduplicate
    seen = set()
    unique = []
    for t in tasks:
        if t.description not in seen:
            seen.add(t.description)
            unique.append(t)

    return unique[:10]


def _extract_errors(assistant_messages: list[str]) -> list[dict]:
    """Finds errors and their solutions."""
    errors = []
    error_patterns = [
        r"(?:error|erro|falha|failed|exception)[\s:]+(.+)",
    ]
    for msg in assistant_messages:
        for pattern in error_patterns:
            matches = re.findall(pattern, msg, re.IGNORECASE)
            for match in matches:
                if len(match) > 10:
                    errors.append({"error": match[:200], "solution": ""})
    return errors[:5]


def _extract_findings(assistant_messages: list[str]) -> list[str]:
    """Extracts important discoveries/findings."""
    findings = []
    markers = [
        "descobri que", "encontrei", "notei que", "importante:",
        "found that", "noticed that", "important:", "key finding",
    ]
    for msg in assistant_messages:
        for line in msg.split("\n"):
            line_lower = line.lower().strip()
            for marker in markers:
                if marker in line_lower and len(line.strip()) > 20:
                    findings.append(line.strip()[:200])
                    break
    return list(dict.fromkeys(findings))[:5]


def save_session_summary(summary: SessionSummary):
    """Saves summary as a markdown file."""
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    path = SESSIONS_DIR / f"session-{summary.session_number:03d}.md"

    lines = [
        f"# Session {summary.session_number:03d} — {summary.date}",
        f"**Slug:** {summary.slug} | **Duration:** ~{summary.duration_minutes}min | **Model:** {summary.model}",
        "",
    ]

    if summary.topics:
        lines.append("## Topics")
        for t in summary.topics:
            lines.append(f"- {t}")
        lines.append("")

    if summary.decisions:
        lines.append("## Decisions")
        for d in summary.decisions:
            lines.append(f"- {d}")
        lines.append("")

    if summary.tasks_completed:
        lines.append("## Completed Tasks")
        for t in summary.tasks_completed:
            lines.append(f"- [x] {t}")
        lines.append("")

    if summary.tasks_pending:
        lines.append("## Pending Tasks")
        for t in summary.tasks_pending:
            if isinstance(t, PendingTask):
                lines.append(f"- [ ] {t.description} (priority: {t.priority})")
            else:
                lines.append(f"- [ ] {t}")
        lines.append("")

    if summary.files_modified:
        lines.append("## Modified Files")
        for f in summary.files_modified:
            lines.append(f"- `{f['path']}` — {f['action']}")
        lines.append("")

    if summary.key_findings:
        lines.append("## Discoveries")
        for f in summary.key_findings:
            lines.append(f"- {f}")
        lines.append("")

    if summary.errors_resolved:
        lines.append("## Resolved Errors")
        for e in summary.errors_resolved:
            lines.append(f"- {e['error']}")
        lines.append("")

    if summary.open_questions:
        lines.append("## Open Questions")
        for q in summary.open_questions:
            lines.append(f"- {q}")
        lines.append("")

    if summary.technical_debt:
        lines.append("## Technical Debt")
        for d in summary.technical_debt:
            lines.append(f"- {d}")
        lines.append("")

    lines.append("## Metrics")
    lines.append(f"- Input tokens: {summary.total_input_tokens:,}")
    lines.append(f"- Output tokens: {summary.total_output_tokens:,}")
    lines.append(f"- Cache tokens: {summary.total_cache_tokens:,}")
    lines.append(f"- Messages: {summary.message_count}")
    lines.append(f"- Tool calls: {summary.tool_call_count}")
    lines.append("")

    # Link to previous session
    if summary.session_number > 1:
        prev = summary.session_number - 1
        lines.append("---")
        lines.append(f"*Previous session: [session-{prev:03d}](session-{prev:03d}.md)*")

    path.write_text("\n".join(lines), encoding="utf-8")
    return path
