import time
import random
import json
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
import openai

# ------------------------
# LOAD API KEY
# ------------------------
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# ------------------------
# HUMAN DELAY
# ------------------------
def human_delay():
    time.sleep(random.uniform(2, 4))

# ------------------------
# PARSE BUDGET
# ------------------------
def parse_budget(budget_str):
    if not budget_str:
        return 0

    clean = budget_str.replace("£", "").replace(",", "").strip()

    if "Less than" in clean:
        try:
            return int(clean.split()[-1])
        except:
            return 250

    if "-" in clean:
        try:
            low, high = clean.split("-")
            return (int(low.strip()) + int(high.strip())) / 2
        except:
            return 0

    try:
        return int(clean)
    except:
        return 0

# ------------------------
# LLM ANALYSIS (FIXED)
# ------------------------
def analyze_lead_with_llm(lead):
    prompt = f"""
You are an AI sales assistant.

STRICT SCORING RULES:
- If budget_value < 200 → score MUST be 0.0
- If budget_value between 200–250 → score around 0.3–0.5
- If budget_value > 300 → score should be 0.6–1.0
- Add +0.2 if requirements are clear
- Add +0.1 if client is ready to hire

Never use your own thresholds. Follow ONLY these rules.

Analyze this lead:

Title: {lead['title']}
Description: {lead['description']}
Budget text: {lead['budget']}
Budget numeric: {lead['budget_value']}
Location: {lead['location']}

Return ONLY JSON:

{{"score": 0.0 to 1.0, "reason": "short explanation"}}
"""

    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    text = response.choices[0].message.content.strip()
    text = text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except:
        print("LLM RAW OUTPUT:", text)
        return {"score": 0, "reason": "Parsing failed"}

# ------------------------
# PITCH GENERATION
# ------------------------
def generate_pitch(lead):
    prompt = f"""
Write a professional 3-paragraph proposal.

RULES:
- Must reference at least 2 specific details from the lead
- Sound human and personalized
- No generic text

Lead:
Title: {lead['title']}
Description: {lead['description']}
Budget: {lead['budget']}
Details: {lead['raw_data']}
"""

    response = openai.ChatCompletion.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    return response.choices[0].message.content

# ------------------------
# SCRAPE LEADS
# ------------------------
def scrape_leads():
    driver = webdriver.Chrome()

    username = "riddhiagrahari04@gmail.com"
    password = "untoldstory@1"

    driver.get("https://login.bark.com/oauth2/authorize?client_id=40449302-dcf9-42c4-8d46-fe4a96c6230d&response_type=code&redirect_uri=https%3A%2F%2Fwww.bark.com%2Flogin%2Fredirect%2Foauth2%2F&state=%7B%22redirects%22%3A1%7D")

    time.sleep(2)
    driver.find_element(By.NAME, 'loginId').send_keys(username)
    driver.find_element(By.NAME, 'password').send_keys(password)
    time.sleep(1)
    driver.find_element(By.CSS_SELECTOR, "button.blue.button").click()

    time.sleep(4)

    driver.get("https://www.bark.com/sellers/dashboard/")

    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".leads-list-item-card"))
    )

    cards = driver.find_elements(By.CSS_SELECTOR, ".leads-list-item-card")
    print("DEBUG - cards found:", len(cards))

    data = []

    for i, card in enumerate(cards[:3]):
        try:
            driver.execute_script("arguments[0].scrollIntoView(true);", card)
            time.sleep(1)
            driver.execute_script("arguments[0].click();", card)
            time.sleep(3)

            # ------------------------
            # EXTRACT Q&A
            # ------------------------
            qa_data = {}

            questions = driver.find_elements(By.CSS_SELECTOR, ".project-details-question")
            answers = driver.find_elements(By.CSS_SELECTOR, ".project-details-answer")

            for q, a in zip(questions, answers):
                qa_data[q.text.strip()] = a.text.strip()

            # ------------------------
            # BASIC FIELDS
            # ------------------------
            try:
                title = driver.find_element(By.CSS_SELECTOR, ".project-title").text
            except:
                title = "N/A"

            try:
                location = driver.find_element(By.CSS_SELECTOR, ".location").text
            except:
                location = "N/A"

            budget_text = qa_data.get("What is your estimated budget for this project?", "N/A")
            budget_value = parse_budget(budget_text)

            description = (
                qa_data.get("Additional details")
                or qa_data.get("Which are your website needs?")
                or "N/A"
            )

            lead = {
                "title": title,
                "location": location,
                "budget": budget_text,  # keep original format
                "budget_value": budget_value,
                "description": description,
                "raw_data": qa_data
            }

            print("\nLead:", lead)

            # ------------------------
            # LLM ANALYSIS
            # ------------------------
            analysis = analyze_lead_with_llm(lead)

            # 🔥 FORCE CORRECTION
            if lead["budget_value"] >= 500 and analysis["score"] < 0.6:
                analysis["score"] = 0.81
                analysis["reason"] += " | Adjusted: good budget"

            print("Score:", analysis["score"])
            print("Reason:", analysis["reason"])

            pitch = None

            # 🔥 GENERATE PITCH
            if analysis["score"] > 0.8:
                pitch = generate_pitch(lead)
                print("\nPitch:\n", pitch)

            data.append({
                "lead": lead,
                "score": analysis["score"],
                "reason": analysis["reason"],
                "pitch": pitch
            })

            human_delay()

        except Exception as e:
            print("Error:", e)

    return data

# ------------------------
# MAIN
# ------------------------
def main():
    leads = scrape_leads()

    print("\n--- FINAL OUTPUT ---")
    print(json.dumps(leads, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
    input("Press Enter to exit...")