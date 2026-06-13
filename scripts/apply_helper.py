import os
import sys
import re

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS_PATH = os.path.join(WORKSPACE_DIR, "tracker", "jobs.md")
PROFILE_PATH = os.path.join(WORKSPACE_DIR, "profile", "profile.md")
RESUME_PATH = os.path.join(WORKSPACE_DIR, "profile", "resume.md")

def read_jobs():
    jobs = {}
    if not os.path.exists(JOBS_PATH):
        return jobs
    with open(JOBS_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    table_started = False
    for line in lines:
        if "|" in line:
            if "Job Title" in line or "---" in line:
                table_started = True
                continue
            if table_started:
                parts = [p.strip() for p in line.split("|")[1:-1]]
                if len(parts) >= 9 and parts[0] != "—":
                    jobs[parts[0]] = {
                        "id": parts[0],
                        "title": parts[1],
                        "company": parts[2],
                        "location": parts[3],
                        "match_pct": parts[4],
                        "applicants": parts[5],
                        "posted": parts[6],
                        "status": parts[7],
                        "apply_link": re.search(r"\((.*?)\)", parts[8]).group(1) if "(" in parts[8] else parts[8],
                        "notes": parts[9] if len(parts) > 9 else ""
                    }
    return jobs

def generate_outreach_materials(job_id):
    jobs = read_jobs()
    if job_id not in jobs:
        print(f"Error: Job ID '{job_id}' not found in tracker/jobs.md.")
        print("Available IDs:", ", ".join(jobs.keys()))
        return
    
    job = jobs[job_id]
    
    # Read candidate profile
    if os.path.exists(PROFILE_PATH):
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            profile_content = f.read()
    else:
        profile_content = "Divya Pratap Singh Bhadoria\nSenior Full Stack LLM Developer at Accenture"
        
    print("=" * 60)
    print(f"GENERATING OUTREACH MATERIALS FOR JOB #{job_id}: {job['title']} at {job['company']}")
    print("=" * 60)
    
    # We will generate a draft directly and print it, or write it to a file.
    # Let's write it to tracker/applications/job_<id>_outreach.md
    output_dir = os.path.join(WORKSPACE_DIR, "tracker", "applications")
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, f"job_{job_id}_outreach.md")
    
    draft = f"""# Outreach Materials: {job['title']} at {job['company']}
**Apply Link:** {job['apply_link']}
**Match Score:** {job['match_pct']}

---

## 1. LinkedIn Connection Request (300-character limit)

Hi [Hiring Manager Name],
I saw your opening for {job['title']} at {job['company']}. I'm a Full Stack LLM Developer at Accenture specializing in LangGraph multi-agent frameworks (reduced testing by 80% at scale) & RAG pipeline design. I'd love to connect and learn more about your AI initiatives.
Best,
Divya

---

## 2. High-Conversion InMail / Connection message (Longer version)

Hi [Hiring Manager Name],

I came across your opening for {job['title']} at {job['company']} and was impressed by your focus on agentic AI solutions. 

I'm a **Full Stack LLM Development Senior Analyst at Accenture** with 2+ years of experience in **Generative AI, Large Language Models, and Agentic AI Architecture**. My background aligns closely with your requirements:

*   **LLM Development & Orchestration:** Deep experience building production-grade workflows using **LangGraph** (designed a 7-agent framework compressing client testing by 80%) and **LangChain**.
*   **Production RAG:** Built scalable, secure RAG implementations with optimized agent routing, achieving ~30% token efficiency.
*   **Infrastructure & Data:** Oracle Cloud Infrastructure Certified (Generative AI Professional) with strong Python, SQL, and data governance practices.

I'd welcome a brief conversation to discuss how my background in shipping enterprise-level multi-agent systems can contribute to the team. 

Looking forward to connecting!

Best regards,
Divya Pratap Singh Bhadoria
dpsbhadoriya111@gmail.com | +91-7049466000
https://www.linkedin.com/in/iamdivyapratap/

---

## 3. Direct Email Outreach

**Subject:** Full Stack LLM Engineer ({job['title']}) - Divya Pratap (Accenture)

Hi [Hiring Manager Name],

I noticed {job['company']} is expanding its Generative AI capabilities. With my background in LLM architectures, multi-agent systems, and production-grade implementations at Accenture, I'd be a strong addition to your team.

I have built:
*   **LangGraph-based agentic frameworks** (7+ specialized agents reducing client testing timelines by 80%).
*   **Optimized RAG implementations** with token consumption reductions of ~30%.
*   **Data Governance & Pipeline Integration** ensuring LLM applications are enterprise-ready.

I have attached my resume and would love to jump on a quick 15-minute call to explore how I can add value to the AI team at {job['company']}.

Best,
Divya Pratap Singh Bhadoria
+91-7049466000 | dpsbhadoriya111@gmail.com
LinkedIn: https://www.linkedin.com/in/iamdivyapratap/
"""
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(draft)
        
    print(f"\nSuccessfully generated outreach materials!")
    print(f"Saved to: tracker/applications/job_{job_id}_outreach.md")
    print("\nDraft Preview:")
    print(draft[:500] + "...\n[Full version written to file]")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python apply_helper.py <job_id>")
        print("Example: python apply_helper.py 1")
    else:
        generate_outreach_materials(sys.argv[1])
