import time
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from phi.agent import Agent
from phi.model.groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def run_wikipedia_healthcheck(url):
    report = {"url": url, "checks": {}, "status": "Working"}

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/140.0.0.0 Safari/537.36"
        )
    }

    # --- Check website reachability ---
    try:
        response = requests.get(url, headers=headers, timeout=10)
        report["checks"]["status_code"] = response.status_code
        if response.status_code != 200:
            report["status"] = "Not Working"
            return report
    except Exception as e:
        report["status"] = "Error"
        report["error"] = str(e)
        return report

    # --- Check search bar (static presence) ---
    soup = BeautifulSoup(response.text, "html.parser")
    report["checks"]["search_bar_presence"] = (
        "Working" if soup.find("input", {"id": "searchInput"}) else "Not Working"
    )

    # --- Selenium setup ---
    options = Options()
    # ❌ Remove headless to make it visible
    # options.add_argument("--headless=new")  # COMMENTED OUT
    options.add_argument("--start-maximized")  # ✅ Open maximized
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    # ✅ Launch browser (visible)
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        driver.get(url)
        time.sleep(3)

        # --- Check search suggestions ---
        try:
            search_box = driver.find_element(By.ID, "searchInput")
            search_box.clear()
            search_box.send_keys("Salman")
            time.sleep(2)
            suggestions = driver.find_elements(By.CSS_SELECTOR, ".cdx-menu-item")
            report["checks"]["search_suggestions"] = "Working" if suggestions else "Not Working"
        except Exception:
            report["checks"]["search_suggestions"] = "Not Working"

        # --- Check if content and images are loaded ---
        try:
            content = driver.find_element(By.ID, "mw-content-text")
            images = driver.find_elements(By.TAG_NAME, "img")
            if content.text.strip() and len(images) > 3:
                report["checks"]["content_and_images"] = "Working"
            else:
                report["checks"]["content_and_images"] = "Not Working"
        except Exception:
            report["checks"]["content_and_images"] = "Not Working"

        # --- Toggle Wide mode ---
        try:
            wide_button = driver.find_element(By.XPATH, "//span[contains(text(),'Wide')]")
            driver.execute_script("arguments[0].click();", wide_button)
            time.sleep(2)
            width = driver.execute_script("return window.innerWidth")
            report["checks"]["wide_mode"] = "Working" if width > 1000 else "Not Working"
        except Exception:
            report["checks"]["wide_mode"] = "Not Working"

    finally:
        # Keep browser open for a few seconds to observe visually
        print("✅ Keeping browser open for 10 seconds so you can see the checks...")
        time.sleep(10)
        driver.quit()

    # --- Final evaluation ---
    if any(v == "Not Working" for v in report["checks"].values()):
        report["status"] = "Not Working"

    return report


# --- AI Summary ---
def evaluate_health_with_ai(report):
    agent = Agent(
        name="Wikipedia HealthCheck Agent",
        model=Groq(
            id="llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY")
        ),
        show_tool_calls=False
    )

    prompt = f"""
    You are a website health inspector.
    Analyze this health check result for Wikipedia:
    {report}

    Respond in a concise, professional tone:
    - Summarize overall status (Working or Not Working)
    - Mention specific components that failed, if any.
    """

    response = agent.run(prompt)
    return response.content

def get_health_summary():
    """Wrapper function to run the check and return (report, summary)."""
    url = "https://en.wikipedia.org/wiki/Salman_Khan"
    report = run_wikipedia_healthcheck(url)
    summary = evaluate_health_with_ai(report)
    return report, summary


# --- Run ---
if __name__ == "__main__":
    # url = "https://en.wikipedia.org/wiki/Salman_Khan"
    # health_report = run_wikipedia_healthcheck(url)
    # ai_summary = evaluate_health_with_ai(health_report)

    # print("\n🩺 Raw Health Report:")
    # print(health_report)

    # print("\n🤖 AI Summary:")
    # print(ai_summary)
    report, summary = get_health_summary()
    print("🩺 Raw Report:", report)
    print("\n🤖 AI Summary:", summary)

