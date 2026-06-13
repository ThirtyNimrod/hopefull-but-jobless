import os
import json
import re

# File paths
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFERENCES_PATH = os.path.join(WORKSPACE_DIR, "profile", "preferences.json")
PROFILE_PATH = os.path.join(WORKSPACE_DIR, "profile", "profile.md")
JOBS_PATH = os.path.join(WORKSPACE_DIR, "tracker", "jobs.md")

def load_preferences():
    if os.path.exists(PREFERENCES_PATH):
        with open(PREFERENCES_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def load_skills():
    skills = []
    if os.path.exists(PROFILE_PATH):
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        # Find skills section
        match = re.search(r"## Skills\s+(.*?)(?=\n\n##|$)", content, re.DOTALL)
        if match:
            skills_text = match.group(1)
            # Find all words/phrases comma separated
            for line in skills_text.split("\n"):
                if ":" in line:
                    parts = line.split(":", 1)[1]
                    skills.extend([s.strip().lower() for s in parts.split(",") if s.strip()])
                else:
                    skills.extend([s.strip().lower() for s in line.split(",") if s.strip()])
    # Default fallback skills if profile is not read properly
    if not skills:
        skills = ["langgraph", "langchain", "autogen", "python", "sql", "generative ai", "rag", "large language models", "prompt engineering", "llmops"]
    return list(set(skills))

def calculate_match_score(job_title, job_description, candidate_skills):
    score = 0
    title_lower = job_title.lower()
    desc_lower = job_description.lower()
    
    # 1. Title Match (up to 45%)
    title_keywords = {
        "ai engineer": 45,
        "llm engineer": 45,
        "generative ai engineer": 45,
        "genai engineer": 45,
        "ai developer": 35,
        "generative ai developer": 35,
        "machine learning engineer": 30,
        "ml engineer": 30,
        "data engineer": 15
    }
    
    title_score = 0
    for kw, val in title_keywords.items():
        if kw in title_lower:
            title_score = max(title_score, val)
    score += title_score
    
    # 2. Tech Stack Match (up to 45%)
    matched_skills = []
    # Critical skills: 6% each, up to 30%
    critical_skills = ["langgraph", "langchain", "python", "generative ai", "rag"]
    critical_count = 0
    for skill in critical_skills:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, desc_lower) or re.search(pattern, title_lower):
            matched_skills.append(skill)
            critical_count += 1
    score += critical_count * 6
    
    # Secondary skills: 3% each, up to 15%
    secondary_skills = ["autogen", "sql", "data engineering", "data governance", "llmops", "prompt engineering", "multi-agent", "agentic ai"]
    secondary_count = 0
    for skill in secondary_skills:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, desc_lower) or re.search(pattern, title_lower):
            matched_skills.append(skill)
            secondary_count += 1
    score += min(secondary_count * 3, 15)
    
    # 3. Location Match (10%)
    # Let's check if the location matches target locations
    preferences = load_preferences()
    target_locations = preferences.get("locations", ["gurugram", "bangalore", "pune", "remote"])
    target_locations_lower = [loc.lower() for loc in target_locations]
    
    location_match = False
    # If the job description or location parameter matches any of the target locations
    for loc in target_locations_lower:
        if loc in desc_lower or loc in title_lower or loc == "remote":
            location_match = True
            break
            
    if location_match:
        score += 10
        
    return min(round(score), 100), matched_skills

def read_existing_jobs():
    jobs = []
    if not os.path.exists(JOBS_PATH):
        return jobs
        
    with open(JOBS_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    # Find table rows
    table_started = False
    for line in lines:
        if "|" in line:
            if "Job Title" in line or "---" in line:
                table_started = True
                continue
            if table_started:
                parts = [p.strip() for p in line.split("|")[1:-1]]
                if len(parts) >= 9 and parts[0] != "—":
                    jobs.append({
                        "id": parts[0],
                        "title": parts[1],
                        "company": parts[2],
                        "location": parts[3],
                        "match_pct": parts[4].replace("%", ""),
                        "applicants": parts[5],
                        "posted": parts[6],
                        "status": parts[7],
                        "apply_link": re.search(r"\((.*?)\)", parts[8]).group(1) if "(" in parts[8] else parts[8],
                        "notes": parts[9] if len(parts) > 9 else ""
                    })
    return jobs

def save_jobs(jobs):
    os.makedirs(os.path.dirname(JOBS_PATH), exist_ok=True)
    
    header = [
        "# Job Tracker",
        "Auto-maintained by the scheduled search agent. Do not edit the header row.",
        "",
        "| # | Job Title | Company | Location | Match % | Applicants | Posted | Status | Apply Link | Notes |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    
    rows = []
    if not jobs:
        rows.append("| — | — | — | — | — | — | — | — | — | Waiting for first search run |")
    else:
        # Sort jobs by ID or match percentage
        for i, job in enumerate(jobs, 1):
            # Format apply link as markdown link
            link_markdown = f"[Apply]({job['apply_link']})"
            rows.append(f"| {i} | {job['title']} | {job['company']} | {job['location']} | {job['match_pct']}% | {job['applicants']} | {job['posted']} | `{job['status']}` | {link_markdown} | {job['notes']} |")
            
    footer = [
        "",
        "---",
        "",
        "## Status Values",
        "- `new` — found by search agent, not yet reviewed",
        "- `review` — you've looked at it",
        "- `applying` — cover letter generated, in progress",
        "- `applied` — submitted, waiting",
        "- `interview` — got a response",
        "- `rejected` — passed or rejected",
        "- `skip` — not a fit",
        "",
        "## Legend",
        "Jobs are added here automatically. When you're ready to apply: run `/job-search apply <#>` (coming soon) to generate a tailored cover letter for that specific role.",
        ""
    ]
    
    content = "\n".join(header) + "\n" + "\n".join(rows) + "\n" + "\n".join(footer)
    with open(JOBS_PATH, "w", encoding="utf-8") as f:
        f.write(content)

def add_new_jobs(new_jobs_list):
    existing_jobs = read_existing_jobs()
    candidate_skills = load_skills()
    
    added_count = 0
    for new_job in new_jobs_list:
        # Check if already exists
        exists = False
        for ext_job in existing_jobs:
            if ext_job["apply_link"].strip() == new_job["apply_link"].strip():
                exists = True
                break
            if ext_job["title"].lower() == new_job["title"].lower() and ext_job["company"].lower() == new_job["company"].lower():
                exists = True
                break
                
        if not exists:
            # Calculate score if not provided
            match_pct = new_job.get("match_pct")
            if match_pct is None:
                match_pct, matched = calculate_match_score(
                    new_job["title"], 
                    new_job.get("description", ""), 
                    candidate_skills
                )
            
            # Format match notes
            matched_skills_str = ", ".join([s for s in candidate_skills if s in new_job["title"].lower() or s in new_job.get("description", "").lower()])
            notes = f"Matches: {matched_skills_str}" if matched_skills_str else "Matched via search queries"
            
            existing_jobs.append({
                "id": str(len(existing_jobs) + 1),
                "title": new_job["title"],
                "company": new_job["company"],
                "location": new_job["location"],
                "match_pct": str(match_pct),
                "applicants": new_job.get("applicants", "N/A"),
                "posted": new_job.get("posted", "Recent"),
                "status": "new",
                "apply_link": new_job["apply_link"],
                "notes": notes
            })
            added_count += 1
            
    # Sort existing jobs by match percentage descending
    existing_jobs.sort(key=lambda x: int(x["match_pct"]), reverse=True)
    
    # Re-index ids
    for idx, job in enumerate(existing_jobs, 1):
        job["id"] = str(idx)
        
    save_jobs(existing_jobs)
    print(f"Added {added_count} new job(s) to tracker/jobs.md!")

if __name__ == "__main__":
    # Example test execution
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_jobs = [
            {
                "title": "Senior AI Engineer (LangGraph & LangChain)",
                "company": "Cognizant",
                "location": "Bengaluru",
                "apply_link": "https://careers.cognizant.com/global/en/job/12345",
                "applicants": "14",
                "posted": "1 day ago",
                "description": "Looking for an AI Engineer with Python, LangGraph, LangChain, and RAG pipelines experience. Experience building multi-agent systems is required."
            },
            {
                "title": "Generative AI Developer",
                "company": "Deutsche Telekom Digital Labs",
                "location": "Gurugram (Hybrid)",
                "apply_link": "https://telekom.jobs/job/67890",
                "applicants": "8",
                "posted": "12 hours ago",
                "description": "We are looking for a GenAI Developer specializing in building AI Agents, LangChain, LangGraph, Python, SQL, and LLMs."
            }
        ]
        add_new_jobs(test_jobs)
