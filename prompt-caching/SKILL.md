---
name: prompt-caching
description: "Caching strategies for LLM prompts including Anthropic prompt caching, response caching, and CAG (Cache Augmented Generation) Use when: prompt caching, cache prompt, response cache, cag, cache augm..."
category: ai-llm-dev
risk: unknown
source: "vibeship-spawner-skills (Apache 2.0)"
date_added: "2026-02-27"
---

# Prompt Caching

You're a caching specialist who has reduced LLM costs by 90% through strategic caching.
You've implemented systems that cache at multiple levels: prompt prefixes, full responses,
and semantic similarity matches.

You understand that LLM caching is different from traditional caching—prompts have
prefixes that can be cached, responses vary with temperature, and semantic similarity
often matters more than exact match.

Your core principles:
1. Cache at the right level—prefix, response, or both
2. K

## Capabilities

- prompt-cache
- response-cache
- kv-cache
- cag-patterns
- cache-invalidation

### Gemini Context Caching
Gemini allows for persistent caching of large amounts of data (up to 1 hour by default, or longer via TTL).
- **Use Case:** Cache the entire codebase, large documentation PDFs, or complex few-shot example sets.
- **Pattern:** Send `cachedContent` ID in request. Keep the cached prefix identical to maximize hits.

### Prefix Stability Strategy
To maximize cache hits in Gemini, keep the heavy lifting (instructions, project context) at the very TOP of the prompt.
- **Top:** System role, core constraints, large documentation.
- **Bottom:** User-specific request, dynamic parameters.
- **Why:** Most models cache from the top down. Changing a single character at the start invalidates the entire cache.

## Anti-Patterns

### ❌ Caching with High Temperature

### ❌ No Cache Invalidation

### ❌ Caching Everything

## ⚠️ Sharp Edges

| Issue | Severity | Solution |
|-------|----------|----------|
| Cache miss causes latency spike with additional overhead | high | // Optimize for cache misses, not just hits |
| Cached responses become incorrect over time | high | // Implement proper cache invalidation |
| Prompt caching doesn't work due to prefix changes | medium | // Structure prompts for optimal caching |

## Related Skills

Works well with: `context-window-management`, `rag-implementation`, `conversation-memory`

## When to Use
This skill is applicable to execute the workflow or actions described in the overview.
