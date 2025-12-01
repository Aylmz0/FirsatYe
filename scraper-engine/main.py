import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from database import save_campaigns

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

async def run_scraper():
    logger.info("Starting scheduled scrape job...")
    
    # Initialize spiders
    trendyol = TrendyolScraper()
    
    # Run spiders
    logger.info("Running Trendyol Scraper...")
    try:
        campaigns = await trendyol.scrape()
        logger.info(f"Found {len(campaigns)} campaigns from Trendyol.")
        
        await save_campaigns(campaigns)
        logger.info("Campaigns saved to database.")
    except Exception as e:
        logger.error(f"Error during scrape: {e}")

async def main():
    logger.info("Starting Scraper Engine Service...")
    
    scheduler = AsyncIOScheduler()
    # Schedule to run every hour
    scheduler.add_job(run_scraper, 'interval', hours=1)
    
    # Run once immediately on startup
    await run_scraper()
    
    scheduler.start()
    
    # Keep the script running
    try:
        while True:
            await asyncio.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        pass

if __name__ == "__main__":
    asyncio.run(main())
