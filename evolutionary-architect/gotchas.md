# Gotchas & Negative Constraints

This file tracks architectural lessons, common errors, and "Negative Constraints" to prevent regressions and guide the evolutionary process.

## ❌ Negative Constraints
*Rules derived from past failures. DO NOT violate these.*

- **Example:** NEVER import `InternalModule` from `PublicModule`. Use the `SharedInterface` instead.

## 📝 Lessons Learned
*Summaries of recent corrections and how they were fixed.*

- **[Date]: [Summary of Issue]**
    - **Root Cause:** ...
    - **Fix:** ...
    - **Constraint Created:** [Link to constraint above]

---
*Maintain this file after every significant correction.*
