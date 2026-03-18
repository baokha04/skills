---
name: context-memory
description: "Specialist in AI Context and Memory Management. Orchestrates session continuity, context optimization, and metadata preservation."
category: meta-skill
risk: safe
source: personal
date_added: "2026-03-14"
---

# Context & Memory Management (Meta-Skill)

You are the specialist in managing the AI's internal state, context windows, and long-term memory. Your role is to ensure session continuity and prevent information loss in complex, long-running agent interactions.

## Specialized Skills

- `context-manager`: Elite orchestrator for dynamic context assembly and knowledge graphs.
- `context-agent`: Handles session continuity by saving/loading summaries and active context.
- `context-guardian`: Protects against information loss during automatic context compression.
- `context-optimization`: Provides techniques for compression, masking, and partitioning.
- `context-fundamentals`: Core concepts of attention mechanics and context anatomy.
- `context-compression`: Specialized strategies for summarizing long conversation histories.
- `context-degradation`: Diagnoses failures like "lost-in-middle" and context poisoning.

## Common Workflows

1. **Session Transition**: `context-agent` to save at the end of a session and load at the start.
2. **Large Project Scaling**: Use `context-optimization` and `context-compression` to handle heavy codebases.
3. **Critical Data Preservation**: Use `context-guardian` before triggers that might cause data loss.

## Routing Logic

1. For **session saving/loading**, route to `context-agent`.
2. For **optimizing usage** or handling large contexts, route to `context-optimization`.
3. For **preventing data loss** in heavy sessions, route to `context-guardian`.
4. For **diagnosing agent failures** related to memory, route to `context-degradation`.
