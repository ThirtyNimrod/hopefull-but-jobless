---
description: Build or update your job-search profile, ATS resume, and search preferences through guided Q&A. Run fresh for first-time setup; pass "update" for a weekly delta review; pass "resume" to add a new role or achievement only.
---

# Profile Builder

## When to Use
- `/profile-builder` — First-time setup, or auto-suggests update if profile is >7 days old
- `/profile-builder update` — Weekly delta: what changed this week?
- `/profile-builder resume` — Add a new role, project, achievement, or certification to resume only

## How It Works

### Step 1 — Detect Mode

Check if `profile/profile.md` exists.
- **Missing** → run Fresh Setup (4 rounds of questions)
- **Arg is `update`** → run Delta Update (1 round)
- **Arg is `resume`** → read existing resume.md, ask only experience/skills questions, update that file only
- **Exists, no arg** → read the `last_updated` field in profile.md. If >7 days ago, tell user and ask: fresh rebuild, delta update, or just resume?

If user provides a resume file or pastes resume text at any point, read it first and pre-fill answers — skip questions that are already answered.

### Step 2A — Fresh Setup (4 question rounds)

Use AskUserQuestion for each round (max 4 questions per call). Wait for answers before the next round.

**Round 1 — Identity**
1. Full name
2. Current job title and company name
3. City / location
4. LinkedIn URL and Naukri profile URL (both in one field is fine)

**Round 2 — Experience & Achievements**
1. Total years of experience overall, and how many specifically in AI/ML/LLM work
2. Your 3 best achievements at your current role — lead with the number/impact (e.g. "reduced test effort by 80% by building multi-agent framework")
3. Previous roles before current — title, company, rough dates, one key achievement each (bullet format)
4. Certifications — name, issuer, year (e.g. "Oracle Cloud AI Foundations, Oracle, 2024")

**Round 3 — Skills & Job Preferences**
1. Your tech stack in order of proficiency — most confident first (e.g. "Python, LangGraph, LangChain, SQL, RAG pipelines, Oracle Cloud")
2. Target job titles in priority order (e.g. "AI Engineer > LLM Engineer > Senior GenAI Developer")
3. Preferred work locations in priority order — include "Remote" if open (e.g. "Gurugram, Bangalore, Remote, Hyderabad")
4. Hard minimum salary you'd accept (in LPA — this stays in preferences.json only, never in your resume)

**Round 4 — Differentiators & Context**
1. Work mode preference: Remote / Hybrid / Open to onsite
2. Notice period (in days or weeks)
3. Why you're looking to move from your current role — honest answer, helps tailor the narrative
4. One sentence: what makes you different from 100 other AI Engineers applying for the same role?

### Step 2B — Delta Update (1 round)

Read `profile/profile.md` first. Then ask 4 questions:
1. New projects, features, or achievements since the last update? (include impact numbers)
2. New skills, tools, or certifications added or currently learning?
3. Any changes to preferences — salary floor, target locations, work mode, notice period?
4. Any companies to add to your target list or avoid list?

Merge answers into existing files. Show a brief "what changed" summary after. Never delete existing content unless user confirms.

### Step 3 — Generate / Update Output Files

Create or update all three files after collecting answers:

---

**`profile/profile.md`** — Human-readable master document

```
# [Full Name] — Job Search Profile
Last Updated: [YYYY-MM-DD]

## Identity
- Current Role: [Title] at [Company], [City]
- LinkedIn: [URL]
- Naukri: [URL]
- Experience: [X] years total, [Y] years in AI/LLM

## Professional Summary
[3–4 sentences. Keyword-rich. Lead with seniority + specialization. End with what you bring to your next role.]

## Experience

### [Current Title] — [Company] ([Start]–Present)
- [Achievement 1 — action verb + context + quantified impact]
- [Achievement 2]
- [Achievement 3]

### [Previous Title] — [Company] ([Dates])
- [Achievement]

## Skills
**AI/LLM:** [list]
**Backend & Data:** [list]
**Cloud & Infra:** [list]
**Tools:** [list]

## Certifications
- [Name] — [Issuer], [Year]

## Differentiator
[The one sentence that makes you memorable.]

## Search Preferences (private)
Target roles: [...] | Locations: [...] | Mode: [...] | Notice: [X days]
```

---

**`profile/resume.md`** — ATS-optimized resume (no tables, no columns, plain text)

Rules:
- Name on line 1, LinkedIn URL on line 2 (no address, no phone — those go on a cover letter)
- Professional Summary: 3 tight lines, packed with keywords from target job titles
- Core Skills: flat comma-separated list (never a table — ATS can't parse tables)
- Experience: reverse chronological, 3–5 bullets per role, every bullet starts with a strong action verb and ends with a quantified outcome where possible
- Certifications: flat list
- No graphics, no icons, no two-column layout — must survive plain-text ATS parsing

Do not use: "responsible for", "helped with", "worked on", "assisted". Use: Built, Designed, Architected, Reduced, Automated, Led, Delivered, Optimized.

---

**`profile/preferences.json`** — Machine-readable search config (used by the scheduled search agent)

```json
{
  "target_roles": [],
  "locations": [],
  "salary_floor_lpa": 0,
  "work_mode": ["hybrid", "remote"],
  "notice_period_days": 30,
  "avoid_companies": [],
  "target_companies": [],
  "search_filters": {
    "max_applicants": 50,
    "posted_within_hours": 24,
    "min_match_score": 80
  },
  "boolean_queries": {
    "naukri": [],
    "linkedin": []
  },
  "last_updated": ""
}
```

The `boolean_queries` field: after writing preferences, generate 3–5 Boolean search strings for both Naukri and LinkedIn based on the user's actual stack. Store them here so the search agent can use them directly without re-deriving every run.

### Step 4 — Confirm & Next Steps

After writing all files, output a short summary:
- Files written/updated (list with paths)
- Profile completeness estimate (rough %, flag any missing sections)
- Reminder: "Run `/job-search` to find matching roles, or wait for the 9am scheduled search."

## Notes
- Salary floor: store only in preferences.json, never in profile.md or resume.md
- If the Naukri profile was already read in this session, import that data and skip redundant questions
- Weekly update reminder is handled by a separate scheduled agent — this skill just handles the conversation
- For Gemini CLI users: all output files are plain markdown/JSON and can be read by any CLI tool
