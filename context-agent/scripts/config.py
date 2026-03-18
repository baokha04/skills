"""
Centralized configuration for Context Agent.
All paths, constants, and limits used by other modules.
"""

from pathlib import Path
import os

# ── Roots ──────────────────────────────────────────────────────────

# Determine the skill root based on the location of this file (scripts/config.py)
CONTEXT_AGENT_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = CONTEXT_AGENT_ROOT.parent

# Allow override via environment variables for greater flexibility
CONTEXT_AGENT_ROOT = Path(os.getenv("CONTEXT_AGENT_ROOT", str(CONTEXT_AGENT_ROOT)))
SKILLS_ROOT = Path(os.getenv("SKILLS_ROOT", str(SKILLS_ROOT)))

# ── Agent Data ─────────────────────────────────────────────────
DATA_DIR = CONTEXT_AGENT_ROOT / "data"
SESSIONS_DIR = DATA_DIR / "sessions"
ARCHIVE_DIR = DATA_DIR / "archive"
LOGS_DIR = DATA_DIR / "logs"
ACTIVE_CONTEXT_PATH = DATA_DIR / "ACTIVE_CONTEXT.md"
PROJECT_REGISTRY_PATH = DATA_DIR / "PROJECT_REGISTRY.md"
DB_PATH = DATA_DIR / "context.db"

# ── Agent session logs ────────────────────────────────────────
# Try to find the agent directory based on the user's home or ENV
HOME = Path.home()
AGENT_PROJECTS_DIR = Path(os.getenv("AGENT_PROJECT_DIR", str(HOME / ".agent" / "projects")))

# Determine the session directory (may need adjustment depending on the env)
# The standardized name for "C:\Users\...\skills" is usually "C--Users-...-skills"
# Here we try to be generic or allow full override.
AGENT_SESSION_DIR = Path(os.getenv("AGENT_SESSION_DIR", str(AGENT_PROJECTS_DIR / "C--Users-baokh-skills")))

MEMORY_DIR = AGENT_SESSION_DIR / "memory"
MEMORY_MD_PATH = MEMORY_DIR / "MEMORY.md"

# ── Limits ─────────────────────────────────────────────────────────
MAX_ACTIVE_CONTEXT_LINES = 150      # MEMORY.md is truncated at 200 lines
MAX_RECENT_SESSIONS = 5             # Recent sessions loaded in the briefing
ARCHIVE_AFTER_SESSIONS = 20         # Archive sessions older than N
MAX_DECISIONS_AGE_DAYS = 30         # Older decisions are pruned
MAX_SEARCH_RESULTS = 10             # Default search results

# ── Detection Patterns ────────────────────────────────────────────
# Words that indicate decisions in the text
DECISION_MARKERS = [
    "decided that", "the decision was", "it was decided", "we defined that",
    "the approach will be", "following with",
    "we chose", "going with", "the approach will be", "decided to",
]

# Words that indicate pending tasks
PENDING_MARKERS = [
    "todo:", "todo(high):", "todo(low):",
    "pending:", "next step", "missing",
    "still need", "pending", "next step",
    "remaining", "left to do", "needs to be done",
]

# Tools that modify files (to detect files_modified)
FILE_MODIFYING_TOOLS = {"Edit", "Write", "NotebookEdit"}
FILE_READING_TOOLS = {"Read", "Glob", "Grep"}

# ── Known Projects ────────────────────────────────────────────
# Mapping of SKILLS_ROOT subdirectories to project names
KNOWN_PROJECTS = {
    "instagram": "Instagram Integration",
    "juntas-comerciais": "Juntas Comerciais Scraper",
    "whatsapp-cloud-api": "WhatsApp Cloud API",
    "context-agent": "Context Agent",
}
