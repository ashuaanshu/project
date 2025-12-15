import time
import csv
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from human_text import HumanTyping


class GoogleScraper:
    def __init__(self):
        """Initialize the scraper with Chrome options"""
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # Background mein chalane ke liye uncomment karein
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Driver setup
        self.typing = HumanTyping() 
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        self.wait = WebDriverWait(self.driver, 10)
        self.scraped_data = []
    
    def search_google(self, keyword):
        """Google search karna"""
        print(f"\n🔍 Searching Google for: {keyword}")
        
        self.driver.get("https://www.google.com/maps/")
        print("open")
        self.typing.random_pause(1,2)
        
        # Search box dhundna aur keyword type karna
        try:
            search_box = self.wait.until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            search_box.click()
            self.typing.random_pause(0.3,0.6)
            self.typing.type_like_human(search_box,keyword)
            # search_box.send_keys(keyword)
            self.typing.random_pause(0.1,0.5)
            search_box.send_keys(Keys.RETURN)
            self.typing.random_pause(2, 3)
           
        except Exception as e:
            print(f"❌ Search error: {e}")
    



def main():
    keyword = "restaurants in Mumbai"  # change your keyword here
    scraper = GoogleScraper()
    try:
        scraper.search_google(keyword)
        print("✅ Search completed.")
    finally:
        scraper.driver.quit()  # Browser band karein


if __name__ == "__main__":
    main()