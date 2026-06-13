import os
import sys
import time
import urllib.parse
import re

# Add current scripts directory to path to import helper functions
scripts_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(scripts_dir)

from search_agent import add_new_jobs, load_preferences

# Try importing Selenium
try:
    from selenium import webdriver
    from selenium.webdriver.edge.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
except ImportError:
    print("Error: Selenium is not installed in the virtual environment.")
    print("Please run: .venv\\Scripts\\pip.exe install selenium")
    sys.exit(1)

def parse_naukri_url(url):
    # Extracts company, location, experience from Naukri URL
    # Example: https://www.naukri.com/job-listings-ai-engineer-generative-ai-python-han-digital-solution-bengaluru-2-to-6-years-070426502020
    # Or: https://www.naukri.com/job-listings-200526500658
    
    # Check if URL is standard listing
    match = re.search(r'/job-listings-(.*?)-(\d+)$', url)
    if not match:
        # Check for numeric-only slug
        num_match = re.search(r'/job-listings-(\d+)$', url)
        if num_match:
            return "Company Details (See Link)", "India", "N/A"
        return "N/A", "India", "N/A"
    
    slug = match.group(1) # ai-engineer-generative-ai-python-han-digital-solution-bengaluru-2-to-6-years
    
    # Try to find experience pattern at the end: e.g., -2-to-6-years or -5-to-10-years or -10-years-or-more
    exp = "N/A"
    exp_match = re.search(r'-(\d+-to-\d+-years|\d+-years-or-more|\d+-to-\d+-year|\d+-to-\d+-years)$', slug)
    if exp_match:
        exp = exp_match.group(1).replace("-", " ")
        slug = slug[:exp_match.start()]
        
    # Now we have: ai-engineer-generative-ai-python-han-digital-solution-bengaluru
    # Let's split by hyphens and try to locate the location. We know some target locations:
    locations = ["bengaluru", "bangalore", "gurugram", "gurgaon", "noida", "pune", "hyderabad", "delhi", "chennai", "mumbai", "ahmedabad", "kolkata", "pune"]
    location = "India"
    
    words = slug.split("-")
    for loc in locations:
        if loc in words:
            location = loc.title()
            # Remove location and anything after it from the slug to find company
            loc_idx = words.index(loc)
            words = words[:loc_idx]
            break
            
    # Now we have title + company in words: ['ai', 'engineer', 'generative', 'ai', 'python', 'han', 'digital', 'solution']
    # If we know the job title from another source, we can try to subtract it.
    company = "N/A"
    if len(words) > 0:
        # Let's take words that are not common title keywords
        title_keywords = [
            "ai", "engineer", "developer", "architect", "lead", "senior", "generative", "genai", "python", 
            "llm", "ml", "machine", "learning", "backend", "full", "stack", "data", "products", "product",
            "software", "qa", "automation", "test", "testing", "platform", "value", "specialist", "expert",
            "professional", "consultant", "scientist", "analytics", "cloud", "deployment", "models", "large",
            "language", "sr", "jr", "mid", "level"
        ]
        company_words = [w for w in words if w not in title_keywords]
        if not company_words:
            # Fallback to last 2 words of slug if everything got filtered
            company_words = words[-2:] if len(words) >= 2 else words
        company = " ".join(company_words).title()
        
    if not company or company.strip() == "":
        company = "Company Details (See Link)"
        
    return company, location, exp

def run_naukri_search():
    preferences = load_preferences()
    queries = preferences.get("boolean_queries", {}).get("naukri", [])
    if not queries:
        queries = ["AI Engineer AND Python AND (LangGraph OR LangChain)"]
        
    print(f"Loaded {len(queries)} Boolean queries from preferences.json")
    
    # Initialize Edge Options
    options = Options()
    # Path to MS Edge User Data
    user_data_path = r"C:\Users\dpsbh\AppData\Local\Microsoft\Edge\User Data"
    options.add_argument(f'--user-data-dir={user_data_path}')
    options.add_argument('--start-maximized')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-software-rasterizer')
    # Exclude logs
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    driver = None
    try:
        print("Launching Microsoft Edge with your logged-in profile...")
        driver = webdriver.Edge(options=options)
    except Exception as e:
        print("\nError: Failed to launch Microsoft Edge.")
        print("This usually happens if Microsoft Edge is already open. Please CLOSE all Edge windows and try again.")
        print(f"Details: {e}")
        return
        
    all_found_jobs = []
    
    try:
        # Run search for the first 2 queries to avoid getting blocked or taking too long
        max_queries = min(2, len(queries))
        for i in range(max_queries):
            query = queries[i]
            print(f"\n[{i+1}/{max_queries}] Searching Naukri.com for: '{query}'")
            
            # Naukri query URL format
            encoded_query = urllib.parse.quote(query)
            search_url = f"https://www.naukri.com/jobs-in-india?k={encoded_query}"
            
            driver.get(search_url)
            
            # Wait for job listings to render (either srp-jobtuple cards or article tags)
            print("Waiting for page load...")
            time.sleep(5)  # Wait for page load and Javascript rendering
            
            try:
                # Wait up to 10 seconds for jobs to appear
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.srp-jobtuple, div.jobTuple, article, a.title"))
                )
            except Exception as wait_err:
                print("Warning: Job listings elements did not load in time. Re-checking page source...")
                
            # Parse page source
            print("Extracting job listings from the page...")
            
            # Find all job elements
            job_elements = driver.find_elements(By.CSS_SELECTOR, "div.srp-jobtuple, div.jobTuple, [class*='jobTuple'], [class*='JobTuple'], article")
            
            # If no container elements found, fall back to parsing title links directly
            if not job_elements:
                print("No standard card containers found. Falling back to title link search...")
                title_links = driver.find_elements(By.CSS_SELECTOR, "a.title, a[href*='/job-listings-']")
                
                # Deduplicate links
                seen_links = set()
                for link in title_links:
                    href = link.get_attribute("href")
                    if href and href not in seen_links:
                        seen_links.add(href)
                        title = link.text.strip()
                        if title:
                            # Try to extract surrounding info (e.g. parent text)
                            parent_text = ""
                            try:
                                parent = link.find_element(By.XPATH, "./ancestor::div[contains(@class,'card') or contains(@class,'tuple') or position()=3]")
                                parent_text = parent.text
                            except:
                                pass
                                
                            company, location, exp = parse_naukri_url(href)
                            all_found_jobs.append({
                                "title": title,
                                "company": company,
                                "location": location,
                                "apply_link": href,
                                "description": parent_text,
                                "applicants": "N/A",
                                "posted": "Recent"
                            })
            else:
                print(f"Found {len(job_elements)} job container elements on page.")
                for elem in job_elements:
                    try:
                        # Find title and link
                        title_elem = elem.find_element(By.CSS_SELECTOR, "a.title, [class*='title'], [class*='jobTitle']")
                        title = title_elem.text.strip()
                        href = title_elem.get_attribute("href")
                        
                        if not title or not href:
                            continue
                            
                        # Find company
                        company = "N/A"
                        try:
                            company_elem = elem.find_element(By.CSS_SELECTOR, "a.comp-name, [class*='company'], [class*='compName']")
                            company = company_elem.text.strip()
                        except:
                            # Fallback: look for text
                            lines = elem.text.split("\n")
                            if len(lines) > 1 and len(lines[1].strip()) > 1:
                                company = lines[1].strip()
                            else:
                                company, _, _ = parse_naukri_url(href)
                                
                        # Find location
                        location = "India"
                        try:
                            loc_elem = elem.find_element(By.CSS_SELECTOR, ".locWdth, [class*='location'], [class*='loc']")
                            location = loc_elem.text.strip()
                        except:
                            # Try from URL
                            _, url_loc, _ = parse_naukri_url(href)
                            if url_loc != "India":
                                location = url_loc
                            
                        # Find applicants
                        applicants = "N/A"
                        try:
                            app_elem = elem.find_element(By.CSS_SELECTOR, "[class*='applicants'], [class*='app-count']")
                            applicants = app_elem.text.strip()
                        except:
                            pass
                            
                        # Find posted label
                        posted = "Recent"
                        try:
                            posted_elem = elem.find_element(By.CSS_SELECTOR, "[class*='posted'], [class*='day']")
                            posted = posted_elem.text.strip()
                        except:
                            pass
                            
                        all_found_jobs.append({
                            "title": title,
                            "company": company,
                            "location": location,
                            "apply_link": href,
                            "description": elem.text,
                            "applicants": applicants,
                            "posted": posted
                        })
                    except Exception as e:
                        # Skip errors on individual job tuples
                        continue
                        
            print(f"Query '{query}' yielded {len(all_found_jobs)} jobs so far.")
            time.sleep(2)  # Rate limit politeness
            
    finally:
        if driver:
            print("Closing Microsoft Edge...")
            driver.quit()
            
    # Add new unique jobs to the tracker
    if all_found_jobs:
        # Filter duplicates in current run
        unique_run_jobs = []
        seen_hrefs = set()
        for j in all_found_jobs:
            if j["apply_link"] not in seen_hrefs:
                seen_hrefs.add(j["apply_link"])
                unique_run_jobs.append(j)
                
        print(f"\nAdding {len(unique_run_jobs)} unique parsed jobs to tracker...")
        add_new_jobs(unique_run_jobs)
    else:
        print("\nNo jobs were extracted from the search. Please verify you are logged in and Naukri.com loaded correctly.")

if __name__ == "__main__":
    run_naukri_search()
