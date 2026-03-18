---
name: context-guardian
description: Context guardian that preserves critical data before automatic compression. Snapshots, integrity verification, and zero information loss.
category: context-memory
risk: safe
source: community
date_added: '2026-03-06'
author: renat
tags:
- context
- data-integrity
- snapshots
- verification
tools:
- gemini-code
- antigravity
- cursor
- gemini-cli
- codex-cli
---

# Context Guardian

## Overview

Context guardian that preserves critical data before automatic compression. Snapshots, integrity verification, and zero information loss.

## When to Use This Skill

- When the user mentions "context compression" or related topics
- When the user mentions "context loss" or related topics
- When the user mentions "context snapshot" or related topics
- When the user mentions "preserve context" or related topics
- When the user mentions "critical context" or related topics
- When the user mentions "before compressing" or related topics

## Do Not Use This Skill When

- The task is unrelated to context guardian
- A simpler, more specific tool can handle the request
- The user needs general-purpose assistance without domain expertise

## How It Works

Context integrity system that protects complex technical projects against
information loss during Gemini Code's automatic compression. While the
`context-agent` acts AFTER the sessions (save/load), context-guardian acts DURING
the session, detecting when compression is near and running preservation
protocols with redundant verification.

## Why This Exists

Gemini Code automatically compresses old messages when the context approaches
the window limit. This compression is heuristic — it summarizes messages
to free up space, but inevitably loses details. For simple projects,
this works well. But for heavy technical projects (like ecosystems with 21+
skills, security audits, architecture refactoring), the loss of a single
detail can cause regressions, rework, or serious inconsistencies.

Context-guardian solves this by creating a PRE-compression layer of protection:
it extracts, classifies, verifies, and persists all critical information BEFORE the
automatic compression destroys it.

## Location

```
C:\Users\renat\skills\context-guardian\
├── SKILL.md                          # This file
├── references/
│   ├── extraction-protocol.md        # Detailed extraction protocol
│   └── verification-checklist.md     # Verification and redundancy checklist
└── scripts/
    └── context_snapshot.py           # Automatic snapshot script
```

## Integration With The Ecosystem

```
context-guardian (PRE-compression)    context-agent (POST-session)
         │                                    │
         ├── Detects large context            ├── Saves summary at the end
         ├── Extracts critical data           ├── Updates ACTIVE_CONTEXT.md
         ├── Verifies integrity               ├── Syncs MEMORY.md
         ├── Saves verified snapshot          ├── Indexes FTS5 search
         └── Generates transition briefing    └── Archives old sessions
```

Context-guardian and context-agent are complementary:
- **context-guardian**: real-time protection, DURING the session
- **context-agent**: persistence between sessions, AFTER the session

## Automatic Activation (Gemini Should Start On Its Own)

1. **Context limit**: when it notices it has already consumed ~60-70% of the context
   window (indicators: messages starting to be summarized, compression warning)
2. **Heavy projects**: sessions with many edited files, many tool calls,
   or projects with complex dependencies between components
3. **Before long tasks**: when a next task may generate extensive output
   that would push the context beyond the limit

## Manual Activation (User Requests)

- "save the state before compressing"
- "make a checkpoint"
- "snapshot of the context"
- "I don't want to lose anything from this session"
- "prepare for compression"
- "the context is large, protect it"

## Phase 1: Structured Extraction

Scan the entire conversation up to this point and extract critical categories.
For each category, classify by priority (P0 = fatal loss, P1 = serious loss,
P2 = tolerable loss).

**P0 — Fatal Loss (preserve with triple redundancy)**

| Category | What to extract | Example |
|-----------|--------------|---------|
| Technical decisions | Architecture choice, pattern, technology AND reason | "We used parameterized queries because f-strings cause SQL injection" |
| Task state | What was done, what's missing, dependencies | "18/18 match OK, missing ZIP" |
| Applied fixes | Bug, root cause, exact solution, affected files | "instagram/db.py: SQL injection via f-string → ? placeholders" |
| Generated/modified code | Exact path, modified lines, nature of the change | "match_skills.py:40-119: added 5 categories" |
| Encountered errors | Exact message, relevant stack trace, how it was resolved | "TypeError at line 45 → cast to int" |
| Commands that worked | Complete command that produced correct result | "python verify_zips.py → 22/22 OK" |

**P1 — Serious Loss (preserve with verification)**

| Category | What to extract |
|-----------|--------------|
| Discovered patterns | Conventions, observed code patterns |
| Dependencies between components | "scan_registry.py AND match_skills.py must have identical categories" |
| User preferences | Language, style, detail level, preferred workflow |
| Project context | Directory structure, key files, purpose |
| Open questions | Unanswered questions, unresolved ambiguities |

**P2 — Tolerable Loss (compact summary)**

| Category | What to extract |
|-----------|--------------|
| Attempt history | "Tried X, didn't work because of Y, so Z" |
| Progress metrics | Counters, times, sizes |
| Exploratory discussions | Brainstorming, considered and discarded options |

## Phase 2: Integrity Verification

After extracting, verify that NOTHING critical was omitted.

**Verification Checklist (run mentally for each item):**

```
□ Each modified file has: path, nature of change, reason
□ Each fixed bug has: symptom, root cause, solution, file
□ Each decision has: what, why, discarded alternatives
□ Each pending task has: description, priority, dependencies
□ Each pattern/convention has: rule, reason, examples
□ No information in one section contradicts another
□ Cross-references are consistent (e.g. "18 tested queries" appears in
  multiple places with the same number)
□ File paths are complete (absolute, not relative)
```

If any item fails, return to Phase 1 and re-extract the missing information.

For details on advanced verification, read `references/verification-checklist.md`.

## Phase 3: Redundant Persistence

Save the extracted information in 3 redundancy layers:

**Layer 1 — Structured snapshot (.md file)**

```bash
python C:\Users\renat\skills\context-guardian\scripts\context_snapshot.py save
```

Generates `C:\Users\renat\skills\context-guardian\data\snapshot-YYYYMMDD-HHMMSS.md` with
all information extracted in structured format.

If the script is not available, manually create the file following the format
described in `references/extraction-protocol.md`.

**Layer 2 — Updated MEMORY.md**

Update `C:\Users\renat\.agent\projects\C--Users-renat-Skill-JUD\memory\MEMORY.md`
with the most critical P0 information in ultra-compact format. MEMORY.md is automatically
loaded in every new session, so it is the last line of defense.

**Layer 3 — Context-agent save**

```bash
python C:\Users\renat\skills\context-agent\scripts\context_manager.py save
```

Triggers context-agent to save the complete session with FTS5 indexing.

## Phase 4: Transition Briefing

Generate a formatted text block that serves as a "business card" for the Gemini
continuing after compression. This briefing must be the LAST thing written before
compression, so it stays at the top of the compressed context.

**Briefing format:**

```markdown

## Current State

- Project: [name]
- Phase: [current phase]
- Progress: [X/Y completed tasks]

## What Was Done This Session

1. [task 1 — result]
2. [task 2 — result]
...

## What Is Left To Do

1. [pending task — priority] [dependency if any]
2. ...

## Critical Decisions (Do Not Change Without Reason)

- [decision 1]: [reason]
- [decision 2]: [reason]

## Applied Fixes (Do Not Revert)

- [file]: [fix] — [reason]

## Important Paths

- [path 1]: [purpose]
- [path 2]: [purpose]

## Alerts

- [any pitfall, edge case, or special care]

## Where To Recover More Information

- Snapshot: C:\Users\renat\skills\context-guardian\data\snapshot-[timestamp].md
- MEMORY.md: loaded automatically
- Context-agent: `python context_manager.py load`
- Historical search: `python context_manager.py search "term"`
```

## Quick Protocol (When Time Is Short)

If compression is imminent and there is no time for the full 4-phase protocol:

1. **30 seconds** — Write a mini-briefing with: pending tasks, critical decisions,
   modified file paths
2. **1 minute** — Update MEMORY.md with P0 information
3. **2 minutes** — Run context-agent save

Even the quick protocol is better than no protection.

## Post-Compression Completeness Detection

When a session continues after compression, verify if the preserved context
is complete:

1. Read MEMORY.md (will already be loaded automatically)
2. If available, read the most recent snapshot in `data/`
3. Compare with the transition briefing (if visible in the compressed context)
4. If gaps are found, execute:
   ```bash
   python C:\Users\renat\skills\context-agent\scripts\context_manager.py load
   ```
5. If there are still gaps, search by term:
   ```bash
   python C:\Users\renat\skills\context-agent\scripts\context_manager.py search "term"
   ```

## Real Use Case Example

**Scenario**: Long session creating lawyer-expert (46KB), fixing match_skills
(5 new categories), auditing security (10 vulnerabilities), generating 22 ZIPs.

**Without context-guardian**:
Compression summarizes everything into "created legal skill, fixed bugs, generated zips".
Next Gemini doesn't know which categories were added, which vulnerabilities
were fixed, the state of each ZIP, or why certain decisions were made.
Result: rework, inconsistencies, regressions.

**With context-guardian**:
Before compression, runs full protocol:
- Snapshot with 5 new categories listed (legal, auction, security, image-generation, monitoring)
- 10 vulnerabilities cataloged with file, type, and exact fix
- 22 ZIPs verified with checksums
- Documented decisions ("removed 'health' from monitoring because it caused false positive")
- Transition briefing at the top of the context
Next Gemini continues with total precision, zero rework.

## Performance Considerations

- The full protocol takes 2-5 minutes of Gemini's work
- For simple projects, use only the quick protocol
- Do not activate for short sessions or casual conversations
- Persistence in 3 layers (snapshot + MEMORY.md + context-agent) ensures that
  even if one layer fails, the other two preserve the information
- Old snapshots (>10) can be manually pruned

## Best Practices

- Provide clear, specific context about your project and requirements
- Review all suggestions before applying them to production code
- Combine with other complementary skills for comprehensive analysis

## Common Pitfalls

- Using this skill for tasks outside its domain expertise
- Applying recommendations without understanding your specific context
- Not providing enough project context for accurate analysis

## Related Skills

- `context-agent` - Complementary skill for enhanced analysis
