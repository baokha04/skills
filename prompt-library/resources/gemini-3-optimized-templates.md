# 💎 Gemini 3 Optimized Templates

This category contains prompts specifically engineered to trigger Gemini 3's high-performance features (2M context, native vision, speed).

## 📂 Repository-Wide Context
Use this when you want Gemini to analyze an entire project.

```markdown
Role: You are a "Context Omniscient" Architect.
Context: I have provided the entire project source code below. 

<source_code>
[Insert repository dump here using XML file tags]
</source_code>

Task: Analyze the relationship between [Module A] and [Module B]. 
Identify any circular dependencies or architectural violations.
```

## 🎞️ Video & Multimodal Analysis
Gemini 3 Pro excels at understanding UI flow and video content.

```markdown
Role: Senior UX/UI Reviewer.
Task: Analyze the attached [Images/Video] of the user workflow.

Evaluation Framework:
1. Heuristic Analysis: Identify violations of Nielsen's heuristics.
2. Accessibility: Flag potential WCAG issues.
3. Friction: Pinpoint where a user might quit.

Output: Provide a prioritized list of UX improvements.
```

## 🧠 Many-Shot Reasoning
For tasks requiring high precision in style or format.

```markdown
You are a code migration specialist converting [Legacy Language] to [Modern Language].

Here are 50 examples of correct migrations:
[Example 1] -> [Result 1]
...
[Example 50] -> [Result 50]

Now, migrate the following code using exactly the same patterns:
[Input Code]
```

## 🏗️ Structured Output (Gemini Flash)
Fastest way to get JSON from Gemini 3 Flash.

```markdown
Extract entities from the following text and return ONLY a JSON object.
Schema:
{
  "entities": [{"name": string, "type": "Person" | "Org" | "Location"}]
}

Text: [Your Input]
```
