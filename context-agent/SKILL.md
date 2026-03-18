---
name: context-agent
description: Context agent for session continuity. Saves summaries, decisions, pending tasks, and loads an automatic briefing in the next session.
category: context-memory
risk: safe
source: community
date_added: '2026-03-06'
author: renat
tags:
- context
- session-management
- continuity
- memory
tools:
- gemini-code
- antigravity
- cursor
- gemini-cli
- codex-cli
---

# Context Agent

## Overview

Context agent for session continuity. Saves summaries, decisions, pending tasks, and loads an automatic briefing in the next session.

## When to Use This Skill

- When the user mentions "save context" or related topics
- When the user mentions "save the context" or related topics
- When the user mentions "next session" or related topics
- When the user mentions "session briefing" or related topics
- When the user mentions "session summary" or related topics
- When the user mentions "session continuity" or related topics

## Do Not Use This Skill When

- The task is unrelated to context agent
- A simpler, more specific tool can handle the request
- The user needs general-purpose assistance without domain expertise

## How It Works

Seamless continuity between Gemini Code sessions. Automatically captures, compresses, and
restores context — topics, decisions, tasks, errors,
modified files, and technical discoveries.

## Location

```
C:\Users\renat\skills\context-agent\
├── SKILL.md
├── scripts/
│   ├── config.py               # Paths and constants
│   ├── models.py               # Dataclasses
│   ├── session_parser.py       # Gemini Code JSONL Parser
│   ├── session_summary.py      # Summary generator
│   ├── active_context.py       # Manages ACTIVE_CONTEXT.md
│   ├── project_registry.py     # Project registry
│   ├── compressor.py           # Compression and archiving
│   ├── search.py               # FTS5 search
│   ├── context_loader.py       # Context loader
│   └── context_manager.py      # CLI entry point
├── references/
│   ├── context-format.md       # Format specification
│   └── compression-rules.md    # Compression rules
└── data/
    ├── sessions/               # session-001.md, session-002.md, ...
    ├── archive/                # Archived sessions
    ├── ACTIVE_CONTEXT.md       # Consolidated context (max 150 lines)
    ├── PROJECT_REGISTRY.md     # Status of all projects
    └── context.db              # SQLite FTS5 for search
```

## Initialization (First Time)

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py init
```

## Save Current Session Context

When the session is ending or before a long task, save the context:

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py save
```

What it does:
1. Finds the most recent JSONL file of the session
2. Parses all messages, tool calls, and results
3. Generates a structured summary (session-NNN.md)
4. Updates ACTIVE_CONTEXT.md with new information
5. Synchronizes with MEMORY.md (loaded in the system prompt)
6. Indexes for full-text search

## Load Context (Briefing)

At the beginning of a new session, load the context:

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py load
```

Generates a briefing with: active projects, pending tasks (by priority),
blockers, recent decisions, conventions, and a summary of recent sessions.

## Quick Status

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py status
```

Summary in a few lines: projects, critical pending items, blockers.

## Search the History

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py search "rate limit"
```

Full-text search (SQLite FTS5) across all sessions — topics, decisions,
errors, files, etc.

## Maintenance

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py maintain
```

Archives old sessions, compresses files, resyncs MEMORY.md,
rebuilds search index.

## Workflow

```
[Session ends]
  → save → session-NNN.md + ACTIVE_CONTEXT.md + MEMORY.md

[New session starts]
  → MEMORY.md is already in the system prompt (automatic)
  → load → detailed briefing with everything needed

[Context grows too much]
  → maintain → archives old sessions, compresses, optimizes
```

## What Gives Captured Each Session

- **Topics**: discussed subjects
- **Decisions**: technical and architectural choices
- **Completed tasks**: what was done
- **Pending tasks**: what is missing (with priority)
- **Modified files**: which files were edited/created
- **Discoveries**: important technical insights
- **Resolved errors**: problems and their solutions
- **Open questions**: unanswered questions
- **Metrics**: tokens consumed, messages, tool calls

## Integration With Memory.Md

ACTIVE_CONTEXT.md is automatically copied to:
`C:\Users\renat\.agent\projects\C--Users-renat-skills\memory\MEMORY.md`

Since MEMORY.md is included in the system prompt of every session, Gemini
always starts knowing the current state of projects, pending tasks,
and decisions made — without needing any manual action.

## References

- For detailed file formats: `references/context-format.md`
- For compression and archiving rules: `references/compression-rules.md`

## Best Practices

- Provide clear, specific context about your project and requirements
- Review all suggestions before applying them to production code
- Combine with other complementary skills for comprehensive analysis

## Common Pitfalls

- Using this skill for tasks outside its domain expertise
- Applying recommendations without understanding your specific context
- Not providing enough project context for accurate analysis

## Related Skills

- `context-guardian` - Complementary skill for enhanced analysis
