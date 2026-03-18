#!/usr/bin/env python3
"""
Context Manager — Entry point CLI for Context Agent.
Orchestrates save, load, status, search, archive, and maintain.

Usage:
  python context_manager.py init              # System bootstrap
  python context_manager.py save [--session PATH]  # Save session context
  python context_manager.py load              # Load context (briefing)
  python context_manager.py status            # Quick status
  python context_manager.py search QUERY      # Search in history
  python context_manager.py briefing          # Full briefing
  python context_manager.py archive           # Archive old sessions
  python context_manager.py maintain          # Auto-maintenance
"""

import argparse
import io
import sys
from pathlib import Path

# Fix Windows console encoding for Unicode output
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config import (
    DATA_DIR, SESSIONS_DIR, ARCHIVE_DIR, LOGS_DIR,
    ACTIVE_CONTEXT_PATH, PROJECT_REGISTRY_PATH,
)
from session_parser import (
    parse_session_file, get_latest_session_file, get_session_metadata,
    extract_files_modified, extract_tool_calls,
)
from session_summary import (
    generate_summary, save_session_summary, get_next_session_number,
)
from active_context import (
    load_active_context, update_active_context,
    save_active_context, sync_to_memory, check_drift,
)
from project_registry import (
    load_registry, save_registry, detect_projects_from_session, update_project,
)
from compressor import auto_maintain as compress_maintain
from context_loader import generate_briefing, get_quick_status
from search import init_search_db, index_session, search as fts_search, reindex_all


def cmd_init(args):
    """Bootstrap: creates initial directories and files."""
    dirs = [DATA_DIR, SESSIONS_DIR, ARCHIVE_DIR, LOGS_DIR]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    # Initialize search database
    init_search_db()

    # Create ACTIVE_CONTEXT.md if it doesn't exist
    if not ACTIVE_CONTEXT_PATH.exists():
        ctx = load_active_context()
        projects = load_registry()
        save_active_context(ctx, projects)

    # Create PROJECT_REGISTRY.md if it doesn't exist
    if not PROJECT_REGISTRY_PATH.exists():
        projects = load_registry()
        save_registry(projects)

    # Sync with MEMORY.md
    sync_to_memory()

    print("Context Agent initialized successfully!")
    print(f"  Data directory: {DATA_DIR}")
    print(f"  Sessions: {SESSIONS_DIR}")
    print(f"  Archive: {ARCHIVE_DIR}")
    print(f"  Active context: {ACTIVE_CONTEXT_PATH}")
    print(f"  Project registry: {PROJECT_REGISTRY_PATH}")


def cmd_save(args):
    """Saves context of the current session."""
    # Find session file
    if args.session:
        session_path = Path(args.session)
    else:
        session_path = get_latest_session_file()

    if not session_path or not session_path.exists():
        print("No session file found.")
        sys.exit(1)

    print(f"Processing session: {session_path.name}")

    # 1. Session parse
    entries = parse_session_file(session_path)
    if not entries:
        print("Empty session — nothing to save.")
        return

    metadata = get_session_metadata(entries)
    session_number = get_next_session_number()

    print(f"  Session #{session_number:03d} — {metadata.get('slug', '?')}")
    print(f"  {metadata.get('message_count', 0)} messages, {metadata.get('tool_call_count', 0)} tool calls")

    # 2. Generate summary
    summary = generate_summary(entries, session_number, metadata)

    # 3. Detect projects touched
    files_mod = extract_files_modified(entries)
    tool_calls = extract_tool_calls(entries)
    projects_touched = detect_projects_from_session(files_mod, tool_calls)
    summary.projects_touched = projects_touched

    # 4. Save session summary
    path = save_session_summary(summary)
    print(f"  Summary saved: {path}")

    # 5. Update project registry
    projects = load_registry()
    for pname in projects_touched:
        projects = update_project(
            projects, pname,
            last_touched=summary.date,
            last_session=session_number,
            status="active",
        )
    save_registry(projects)

    # 6. Update active context
    ctx = load_active_context()
    ctx = update_active_context(ctx, summary)
    save_active_context(ctx, projects)

    # 7. Sync with MEMORY.md
    sync_to_memory()
    print("  MEMORY.md synchronized")

    # 8. Index for search
    init_search_db()
    sections = {
        "topics": "\n".join(summary.topics),
        "decisions": "\n".join(summary.decisions),
        "tasks_completed": "\n".join(summary.tasks_completed),
        "tasks_pending": "\n".join(
            t.description if hasattr(t, 'description') else str(t)
            for t in summary.tasks_pending
        ),
        "files_modified": "\n".join(f["path"] for f in summary.files_modified),
        "key_findings": "\n".join(summary.key_findings),
        "errors": "\n".join(e["error"] for e in summary.errors_resolved),
    }
    index_session(session_number, summary.date, sections)
    print("  Search index updated")

    print(f"\nSession {session_number:03d} context saved successfully!")
    print(f"  Topics: {len(summary.topics)}")
    print(f"  Decisions: {len(summary.decisions)}")
    print(f"  Completed tasks: {len(summary.tasks_completed)}")
    print(f"  Pending tasks: {len(summary.tasks_pending)}")
    print(f"  Modified files: {len(summary.files_modified)}")


def cmd_load(args):
    """Loads context — full briefing."""
    briefing = generate_briefing()
    print(briefing)


def cmd_status(args):
    """Quick status."""
    status = get_quick_status()
    print(status)

    # Check drift
    if check_drift():
        print("\n⚠ ACTIVE_CONTEXT.md and MEMORY.md are out of sync.")
        print("  Run: python context_manager.py maintain")


def cmd_search(args):
    """Search in history."""
    query = " ".join(args.query)
    if not query:
        print("Provide a search term.")
        sys.exit(1)

    init_search_db()
    results = fts_search(query)

    if not results:
        print(f"No results for: {query}")
        return

    print(f"Results for '{query}':")
    print()
    for r in results:
        print(f"  [session-{r.session_number:03d}] ({r.date}) [{r.section}]")
        print(f"    {r.snippet}")
        print()


def cmd_briefing(args):
    """Detailed briefing."""
    briefing = generate_briefing()
    print(briefing)


def cmd_archive(args):
    """Archive old sessions."""
    from session_summary import get_next_session_number
    current = get_next_session_number() - 1
    if current <= 0:
        print("No sessions to archive.")
        return

    compress_maintain(current)
    print(f"Maintenance completed. Most recent session: {current:03d}")


def cmd_maintain(args):
    """Auto-maintenance: archive, compress, synchronize."""
    from session_summary import get_next_session_number
    current = get_next_session_number() - 1

    # 1. Archive old sessions
    if current > 0:
        compress_maintain(current)
        print("Old sessions archived.")

    # 2. Check and correct drift
    if check_drift():
        sync_to_memory()
        print("MEMORY.md resynchronized.")

    # 3. Reindex search
    init_search_db()
    reindex_all(SESSIONS_DIR)
    print("Search index rebuilt.")

    print("\nMaintenance completed.")


def main():
    parser = argparse.ArgumentParser(
        description="Context Agent — Context management between sessions",
    )
    subparsers = parser.add_subparsers(dest="command", help="Command")

    # init
    subparsers.add_parser("init", help="System bootstrap")

    # save
    save_parser = subparsers.add_parser("save", help="Save session context")
    save_parser.add_argument("--session", help="Path to specific JSONL file")

    # load
    subparsers.add_parser("load", help="Load context (briefing)")

    # status
    subparsers.add_parser("status", help="Quick status")

    # search
    search_parser = subparsers.add_parser("search", help="Search in history")
    search_parser.add_argument("query", nargs="+", help="Search term")

    # briefing
    subparsers.add_parser("briefing", help="Full briefing")

    # archive
    subparsers.add_parser("archive", help="Archive old sessions")

    # maintain
    subparsers.add_parser("maintain", help="Auto-maintenance")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    commands = {
        "init": cmd_init,
        "save": cmd_save,
        "load": cmd_load,
        "status": cmd_status,
        "search": cmd_search,
        "briefing": cmd_briefing,
        "archive": cmd_archive,
        "maintain": cmd_maintain,
    }

    commands[args.command](args)


if __name__ == "__main__":
    main()
