# AI-Driven Job Search Automation

An automated, local job search assistant and career strategist. This project automates the process of finding, matching, scoring, and drafting applications for **AI Engineer**, **LLM Engineer**, and **Generative AI Developer** positions in India, specifically leveraging the candidate's logged-in Microsoft Edge profile.

---

## 📂 Project Organization

*   **`profile/`**: Master resume, config files, and candidate profiles.
    *   [preferences.json](file:///D:/Claude/hopefull-but-jobless/profile/preferences.json) - Contains Boolean search queries, target salary, locations, and filters.
    *   [profile.md](file:///D:/Claude/hopefull-but-jobless/profile/profile.md) - Master document for the candidate profile.
    *   [resume.md](file:///D:/Claude/hopefull-but-jobless/profile/resume.md) - ATS-clean plain-text resume.
*   **`scripts/`**: Python automation scripts.
    *   [naukri_search.py](file:///D:/Claude/hopefull-but-jobless/scripts/naukri_search.py) - Uses Selenium to search Naukri.com via your logged-in Edge browser.
    *   [search_agent.py](file:///D:/Claude/hopefull-but-jobless/scripts/search_agent.py) - Matches, scores, deduplicates, and saves jobs to the tracker.
    *   [apply_helper.py](file:///D:/Claude/hopefull-but-jobless/scripts/apply_helper.py) - Generates tailored connection requests and outreach emails.
*   **`tracker/`**: Job logs and applications.
    *   [jobs.md](file:///D:/Claude/hopefull-but-jobless/tracker/jobs.md) - Main job tracker table sorted by Match %.
    *   `applications/` - Folder where outreach drafts are saved by Job ID.
*   **`docs/`**: Core concepts, history, and architectural diagrams.
    *   [Core Concept](file:///D:/Claude/hopefull-but-jobless/docs/idea/concept.md) - Deep dive into why and how this system works.
    *   [Session 1 Summary](file:///D:/Claude/hopefull-but-jobless/docs/history/session_1_summary.md) - Record of the profile optimizations applied in browser.
    *   [Architecture & Workflow](file:///D:/Claude/hopefull-but-jobless/docs/architecture/workflow.md) - Detailed breakdown of file structures and scoring algorithms.

---

## 🚀 Getting Started

### Prerequisites

1.  **Python 3.10+**: Ensure Python is installed on your local machine.
2.  **Microsoft Edge**: Make sure you have logged into your LinkedIn and Naukri.com accounts on Microsoft Edge.
3.  **Close Edge Windows**: Close all active Microsoft Edge windows before running searches so the script can access your user profile folder lock.

### Setup

All dependencies are isolated inside a local virtual environment:

```powershell
# Create the virtual environment
python -m venv .venv

# Upgrade pip
.venv\Scripts\python.exe -m pip install --upgrade pip

# Install required libraries (Selenium, Requests, BeautifulSoup, etc.)
.venv\Scripts\pip.exe install requests beautifulsoup4 lxml tabulate rich python-dotenv selenium
```

---

## 🛠️ Usage

### 1. Find New Jobs
Run the Edge browser scraper to find job listings, score them against your profile, and append them to the tracker:

```powershell
.venv\Scripts\python.exe scripts/naukri_search.py
```

*Results will automatically populate in [jobs.md](file:///D:/Claude/hopefull-but-jobless/tracker/jobs.md).*

### 2. Review the Tracker
Open the [jobs.md](file:///D:/Claude/hopefull-but-jobless/tracker/jobs.md) file to inspect the scraped jobs. The table is automatically sorted by **Match Score** descending, prioritizing roles requiring `LangGraph`, `LangChain`, `RAG`, and `Python` in your target locations.

### 3. Generate Outreach Materials
When you find a job you want to apply to (e.g. Job ID `6`), run the helper script to create tailored outreach materials:

```powershell
.venv\Scripts\python.exe scripts/apply_helper.py 6
```

This will write a structured outreach draft containing:
*   A **300-character LinkedIn request** note.
*   A **LinkedIn InMail message**.
*   A **cold email to the hiring manager**.

*Saved to:* `tracker/applications/job_6_outreach.md`

---

## ⏰ Background Automation

The project includes a scheduled task registered locally:
*   **Schedule**: Monday to Friday at **10:00 AM** (local time).
*   **Behavior**: It automatically wakes up in the background, launches the Edge search scrape, calculates matching scores, and adds any new jobs to [jobs.md](file:///D:/Claude/hopefull-but-jobless/tracker/jobs.md).
*   **Tip**: Ensure Edge is closed around 10:00 AM so the background script can run successfully.
