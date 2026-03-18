"""
Context Agent data models.
Pure dataclasses with no external dependencies.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class SessionEntry:
    """An individual entry from the Gemini Code JSONL log."""
    type: str                          # "user" | "assistant" | "queue-operation"
    timestamp: str                     # ISO 8601
    session_id: str
    slug: str = ""
    role: str = ""                     # "user" | "assistant"
    content: str = ""                  # Message text
    tool_calls: list = field(default_factory=list)   # [{name, input}]
    token_usage: dict = field(default_factory=dict)  # {input, output, cache_read}
    model: str = ""
    files_modified: list = field(default_factory=list)


@dataclass
class PendingTask:
    """Pending task identified in a session."""
    description: str
    priority: str = "medium"           # "high" | "medium" | "low"
    source_session: int = 0            # Session number where it was created
    created_date: str = ""
    context: str = ""                  # Additional context about the task
    completed: bool = False


@dataclass
class ProjectInfo:
    """Information about a tracked project/skill."""
    name: str
    path: str = ""
    status: str = "active"             # "active" | "paused" | "completed"
    last_touched: str = ""             # Date of last interaction
    last_session: int = 0              # Number of last session
    next_actions: list = field(default_factory=list)
    dependencies: list = field(default_factory=list)


@dataclass
class SessionSummary:
    """Structured summary of a Gemini Code session."""
    session_number: int
    session_id: str = ""
    slug: str = ""
    date: str = ""                     # YYYY-MM-DD
    start_time: str = ""               # HH:MM
    end_time: str = ""                 # HH:MM
    duration_minutes: int = 0
    model: str = ""

    # Content
    topics: list = field(default_factory=list)
    decisions: list = field(default_factory=list)
    tasks_completed: list = field(default_factory=list)
    tasks_pending: list = field(default_factory=list)       # list[PendingTask]
    files_modified: list = field(default_factory=list)      # list[{path, action}]
    key_findings: list = field(default_factory=list)
    errors_resolved: list = field(default_factory=list)     # list[{error, solution}]
    open_questions: list = field(default_factory=list)
    technical_debt: list = field(default_factory=list)

    # Metrics
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_cache_tokens: int = 0
    message_count: int = 0
    tool_call_count: int = 0

    # Projects touched in this session
    projects_touched: list = field(default_factory=list)


@dataclass
class ActiveContext:
    """Consolidated active context from all sessions."""
    last_updated: str = ""
    projects: list = field(default_factory=list)             # list[ProjectInfo]
    pending_tasks: list = field(default_factory=list)        # list[PendingTask]
    recent_decisions: list = field(default_factory=list)     # list[{session, text}]
    active_blockers: list = field(default_factory=list)
    conventions: list = field(default_factory=list)
    recent_sessions: list = field(default_factory=list)      # list[{number, summary}]
    total_sessions: int = 0


@dataclass
class SearchResult:
    """Search result in session history."""
    session_number: int
    date: str
    snippet: str
    section: str                       # Which section it was found in
    relevance: float = 0.0
