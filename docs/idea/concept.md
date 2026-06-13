# Core Concept: AI-Assisted Job Search Automation

The project is born out of a common developer pain point: **manual job hunting is time-consuming, noisy, and highly inefficient.** Traditional workflows involve browsing job portals (like Naukri.com and LinkedIn) for hours, manually filtering out irrelevant postings, and writing generic cover letters that get ignored.

This repository provides a **fully automated, local AI Career Strategist** that runs on your local machine, leverages your logged-in browser session, and helps you find, track, and apply for high-probability AI/ML positions before other applicants.

---

## The Core Problem

1. **Noise and Irrelevance:** Standard search bars on job boards return a high volume of generic software engineering or data entry roles, hiding specialized GenAI/LLM roles.
2. **Timing is Key:** Roles with high application volumes (100+ candidates) have extremely low callback rates. Being an "early applicant" (first 50) is crucial.
3. **Session Walls:** Scrapers run from serverless backends or headless environments immediately get blocked by Cloudflare or login walls.
4. **Outreach Fatigue:** Crafting tailored cold messages, LinkedIn requests, and emails for dozens of roles is exhausting.

---

## The Concept Solution

This repository implements a **Local Browser-Connected Job Agent**:

```mermaid
graph TD
    A[Scheduler / Cron Trigger] --> B[Selenium Edge Automation]
    B -->|Uses Logged-In Browser Profile| C[Naukri.com Search]
    C -->|Extracts Slugs/Job Cards| D[scripts/naukri_search.py]
    D -->|Calls Scoring Engine| E[scripts/search_agent.py]
    E -->|Loads profile/preferences.json| F[Semantic Filtering & Scoring]
    F -->|Appends New Matches| G[tracker/jobs.md]
    G -->|User Selects Job ID| H[scripts/apply_helper.py]
    H -->|Generates tailored assets| I[Outreach Markdown Draft]
```

### Key Elements of the Workflow:

1. **Profile Coherence:** Optimizing the online Naukri and LinkedIn profiles with specific, high-ranking keywords (e.g., `LangGraph`, `RAG`, `Multi-Agent Systems`) to align with job descriptions.
2. **Boolean Search Orchestration:** Generating highly optimized Boolean queries tailored specifically to the candidate's exact tech stack.
3. **Browser Identity Re-Use:** Running browser automation (Selenium) locally using the candidate's actual Edge/Chrome user profile folder. This allows the script to search under the candidate's authenticated session, bypassing bot blocks.
4. **Algorithmic Match Scoring:** Calculating a multidimensional match score (0-100) based on title match weight, critical skill overlap, secondary skill overlap, and location matching.
5. **Deduplication and Tracking:** Maintaining a markdown-based database (`tracker/jobs.md`) where jobs are appended and marked as `new`, `applying`, `interview`, etc.
6. **Instant Asset Creation:** Tailoring InMails, connection requests, and emails for any job ID in the tracker dynamically using profile facts.
