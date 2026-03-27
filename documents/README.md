# 📂 Documents Guide — How to Add Your Content

This folder is where **your real content** lives. The chatbot can only answer
questions using what's in here, so the richer and more structured these docs are,
the better the answers will be.

---

## Folder Structure

```
documents/
├── cvs/              ← Your resumes / CVs (top 5-10 role variants)
├── portfolio/        ← Project case studies, Notion exports
├── star_stories/     ← Behavioral interview answers (STAR format)
├── linkedin/         ← LinkedIn profile export
├── skills/           ← Skills, tools, certifications, interests
└── README.md         ← This file
```

---

## Format Guidelines

### Preferred: Markdown (`.md`)
Markdown works best because it preserves structure (headings, bullets, bold)
which helps the chunker keep context together.

### Also supported
- `.txt` — plain text
- `.pdf` — resumes, certificates
- `.docx` — Word documents

---

## How to Structure Each Document

### CVs (`cvs/`)
Name files descriptively:
```
ai_pm_resume_2026.md
product_manager_resume_2026.md
technical_pm_resume_2026.md
```

### Portfolio Projects (`portfolio/`)
Each project should be a separate file:
```
portfolio/
├── project_ecommerce_search.md
├── project_ai_content_moderation.md
└── project_user_onboarding_redesign.md
```

**Recommended template:**
```markdown
# Project: [Name]

## Overview
One paragraph summary.

## My Role
Your title and responsibilities.

## Problem
What problem were you solving?

## Approach
What did you do? (product thinking, research, decisions)

## Key Decisions & Tradeoffs
What tradeoffs did you navigate?

## Results & Impact
Quantified outcomes wherever possible.

## Tools & Technologies
What you used.
```

### STAR Stories (`star_stories/`)
```markdown
# STAR: [Topic — e.g., "Influenced Without Authority"]

## Category
Leadership / Conflict Resolution / Data-Driven Decision / etc.

## Situation
Context and background.

## Task
What was your specific responsibility?

## Action
What did you actually do? (Be specific.)

## Result
What happened? Quantify if possible.
```

### LinkedIn (`linkedin/`)
Export your LinkedIn profile or manually create:
```markdown
# LinkedIn Profile

## Headline
Your headline.

## About
Your about section.

## Experience
### [Role] at [Company] (Date - Date)
- Bullet points of responsibilities and achievements

## Education
...

## Skills
...

## Recommendations
Paste any relevant recommendations.
```

### Skills & Interests (`skills/`)
```markdown
# Skills & Capabilities

## Product Management
- User research, PRDs, roadmapping, A/B testing, ...

## AI / ML
- RAG, LLMs, prompt engineering, embeddings, ...

## Technical
- Python, SQL, APIs, system design, ...

## Tools
- Jira, Figma, Notion, Amplitude, ...

## Certifications
- ...

## Interests
- ...
```

---

## Tips for Best Results

1. **Be specific** — "Increased retention by 15% in 3 months" beats "Improved retention"
2. **Use headings** — The chunker uses headings to keep related content together
3. **One topic per file** — Don't cram everything into one giant document
4. **Include dates** — Helps the chatbot give temporally accurate answers
5. **Remove confidential info** — Anonymize company names if needed
6. **Aim for 15-25 documents** — This gives enough depth for diverse questions
