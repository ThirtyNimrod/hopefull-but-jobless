# Architecture & Workflow

This project is built around three main Python scripts, a local virtual environment, and a CLI background task scheduler.

---

## 1. Directory Structure

```
hopefull-but-jobless/
├── .venv/                   # Python virtual environment (ignored by Git)
├── docs/                    # Architectural and project documentation
│   ├── idea/                # Core concepts and diagrams
│   ├── history/             # Session run summaries and change logs
│   └── architecture/        # Workflow and scripts specifications
├── profile/                 # Profile, ATS Resume, and Config files
│   ├── preferences.json     # Search preferences & Boolean strings
│   ├── profile.md           # Master profile info and certifications
│   └── resume.md            # Plain-text, parseable ATS Resume
├── scripts/                 # Core python script executables
│   ├── apply_helper.py      # Generates InMails/Outreach messages by Job ID
│   ├── naukri_search.py     # Edge browser Selenium scraper
│   └── search_agent.py      # Scoring, sorting, and markdown table writer
└── tracker/                 # Application tracking databases
    ├── jobs.md              # Auto-updated list of parsed jobs
    ├── applied.md           # Jobs where application was submitted
    └── applications/        # Folder containing generated outreach files
```

---

## 2. Core Scripts Details

### A. Scraper Engine: `scripts/naukri_search.py`
This script executes the browser automation:
1.  Loads the Microsoft Edge browser using your local user profile (`C:\Users\dpsbh\AppData\Local\Microsoft\Edge\User Data`).
2.  Navigates directly to Naukri.com search URLs constructed from your Boolean queries in `preferences.json`.
3.  Attempts to find job cards. If elements fail to parse due to dynamic rendering updates, it falls back to extracting links containing `/job-listings-`.
4.  **Slug Parser (`parse_naukri_url`)**: Resolves the company name, location, and experience limits directly from the URL path.
5.  Passes list of discovered jobs to the scoring engine.

### B. Match Scoring Engine: `scripts/search_agent.py`
This script handles data integrity and scoring:
1.  **Title Match (Max 45%)**: Computes weight based on alignment with target designations (`AI Engineer` = 45%, `Machine Learning Engineer` = 30%, etc.).
2.  **Tech Stack Match (Max 45%)**: Splits matched words into:
    *   *Critical Skills* (`LangGraph`, `LangChain`, `RAG`, `Python`, `Generative AI`): 6% per match (Max 30%).
    *   *Secondary Skills* (`AutoGen`, `SQL`, `Data Governance`, `LLMOps`, `Agentic AI`): 3% per match (Max 15%).
3.  **Location Match (Max 10%)**: Checks if the description mentions preferred hubs (`Gurugram`, `Bangalore`, `Pune`, `Remote`).
4.  **Deduplication**: Inspects existing rows in `tracker/jobs.md` by matching apply links and company-title pairs to prevent duplicates.
5.  **Markdown Updater**: Sorts all rows by Match % descending and re-indexes Job IDs.

### C. Application Helper: `scripts/apply_helper.py`
This script generates outreach materials:
1.  Accepts a Job ID from the terminal (e.g. `python apply_helper.py 6`).
2.  Retrieves the job title, company name, and link from `tracker/jobs.md`.
3.  Compiles candidate facts from `profile/profile.md` (e.g. OCI certs, LangGraph testing framework achievement).
4.  Drafts and saves three outreach assets in `tracker/applications/job_<id>_outreach.md`:
    *   A **300-character LinkedIn request** message.
    *   A **high-conversion InMail / connection note**.
    *   A **cold email to the hiring manager**.

---

## 3. Scheduled Background Scrapes

To prevent you from having to run searches manually, a background agent scheduler is active in the CLI:
*   **Trigger:** Monday to Friday at 10:00 AM (local time).
*   **Task:** Automatically wakes up, executes `naukri_search.py`, scrapes fresh listings, and updates `tracker/jobs.md`.
*   **Requirement:** Ensure your Microsoft Edge app windows are closed before the trigger time so Selenium can acquire the profile folder lock.
