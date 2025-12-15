from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScrapeRequest(BaseModel):
    query: str
    max_results: int = 20

def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def scrape_google_maps(query: str, max_results: int = 20):
    driver = setup_driver()
    results = []
    
    try:
        search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
        driver.get(search_url)
        
        time.sleep(5)
        
        scrollable_div = driver.find_element(By.CSS_SELECTOR, "div[role='feed']")
        
        for _ in range(5):
            driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight', scrollable_div)
            time.sleep(2)
        
        place_elements = driver.find_elements(By.CSS_SELECTOR, "div[role='feed'] > div > div > a")
        
        for idx, element in enumerate(place_elements[:max_results]):
            try:
                aria_label = element.get_attribute("aria-label")
                href = element.get_attribute("href")
                
                element.click()
                time.sleep(3)
                
                try:
                    name = driver.find_element(By.CSS_SELECTOR, "h1").text
                except:
                    name = aria_label
                
                try:
                    rating = driver.find_element(By.CSS_SELECTOR, "div[role='img'][aria-label*='stars']").get_attribute("aria-label")
                except:
                    rating = "No rating"
                
                try:
                    address = driver.find_element(By.CSS_SELECTOR, "button[data-item-id='address']").text
                except:
                    address = "N/A"
                
                try:
                    phone = driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='phone']").text
                except:
                    phone = "N/A"
                
                try:
                    website = driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']").get_attribute("href")
                except:
                    website = "N/A"
                
                results.append({
                    "name": name,
                    "rating": rating,
                    "address": address,
                    "phone": phone,
                    "website": website,
                    "maps_url": href
                })
                
                driver.back()
                time.sleep(2)
                
            except Exception as e:
                print(f"Error extracting place {idx}: {str(e)}")
                continue
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping error: {str(e)}")
    
    finally:
        driver.quit()
    
    return results

@app.get("/")
def read_root():
    return {"message": "Google Maps Scraper API", "status": "running"}

@app.post("/scrape")
async def scrape_maps(request: ScrapeRequest):
    try:
        results = scrape_google_maps(request.query, request.max_results)
        return {
            "success": True,
            "query": request.query,
            "total_results": len(results),
            "data": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))