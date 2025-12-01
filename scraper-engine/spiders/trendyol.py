from playwright.async_api import async_playwright
from utils.cleaner import Cleaner

class TrendyolScraper:
    def __init__(self):
        self.url = "https://www.trendyol.com/yemek/firsatlar" # Example URL
        
    async def scrape(self):
        campaigns = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto(self.url, timeout=60000)
                # Wait for content to load
                # Note: Selectors need to be updated based on actual site structure
                # This is a placeholder structure
                await page.wait_for_load_state("networkidle")
                
                # Example selector logic
                cards = await page.query_selector_all(".campaign-card") # Hypothetical class
                
                for card in cards:
                    title_el = await card.query_selector(".title")
                    desc_el = await card.query_selector(".description")
                    
                    title = await title_el.inner_text() if title_el else ""
                    description = await desc_el.inner_text() if desc_el else ""
                    
                    if title:
                        campaigns.append({
                            "title": Cleaner.clean_text(title),
                            "description": Cleaner.clean_text(description),
                            "discount": Cleaner.extract_discount(title + " " + description),
                            "platform": "Trendyol Yemek"
                        })
                        
            except Exception as e:
                print(f"Error scraping Trendyol: {e}")
            finally:
                await browser.close()
                
        return campaigns
