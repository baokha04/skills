# Compression and Archiving Rules

## When to Archive

A session is a candidate for archiving when:
- It is more than 20 sessions in the past
- Configurable via `ARCHIVE_AFTER_SESSIONS` in `config.py`

## What to Keep in the Archive

Preserved sections (durable information):
- **Topics**: always kept
- **Decisions**: always kept (form the knowledge base)
- **Pending tasks**: kept if not yet completed
- **Discoveries**: always kept
- **Resolved errors**: always kept (avoids rework)

Removed sections (ephemeral information):
- **Metrics**: tokens, counters (transient data)
- **Modified files**: granular details unnecessary in the long term
- **Technical debt**: often already resolved

## Archive Consolidation

When `archive/` accumulates 5+ individual sessions, they are consolidated
into a single `ARCHIVE_YYYY.md` with an ultra-compact format:

```markdown
# Consolidated Archive — 2026

### Session 001 — 2026-01-15
  - Architecture decision
  - Database decision

### Session 002 — 2026-01-20
  - API decision
```

Only headers and decisions are kept in the consolidation.

## Maintenance of ACTIVE_CONTEXT.md

To maintain the 150-line limit:

1. **Completed tasks**: automatically removed when saving a new session
2. **Old decisions**: pruned after 30 days (configurable)
3. **Recent sessions**: only the last 5 are kept
4. **Resolved blockers**: removed when no longer mentioned
5. **Conventions**: kept permanently (rarely change)

## Drift Detection

The system checks if `ACTIVE_CONTEXT.md` and `MEMORY.md` are synchronized.
If they diverge (manual edit, corruption), `maintain` corrects it automatically.

## Auto-Maintenance Flow

```
maintain
  ├── Check old sessions → archive
  ├── Consolidate archive if necessary
  ├── Check ACTIVE_CONTEXT ↔ MEMORY.md drift → synchronize
  └── Reindex FTS5 search
```
