"""
Example usage of the E-commerce Scraper
"""

from scraper import EcommerceScraper
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

def example_swiggy():
    """Example: Scrape Swiggy Instamart"""
    scraper = EcommerceScraper(headless=False, wait_time=10)
    
    try:
        # Scrape Swiggy Instamart
        url = "https://www.swiggy.com/instamart"
        items = scraper.scrape_swiggy(url)
        
        print(f"\nScraped {len(items)} items from Swiggy")
        
        # Save to CSV
        scraper.save_to_csv(items, 'swiggy_data.csv')
        
        # Save to JSON
        scraper.save_to_json(items, 'swiggy_data.json')
        
        # Print first few items
        for item in items[:5]:
            print(f"\nItem: {item['Item Name']}")
            print(f"MRP: {item['MRP']}")
            print(f"MOP: {item['MOP']}")
            print(f"Date: {item['Date']}")
    
    finally:
        scraper.close()


def example_zepto():
    """Example: Scrape Zepto"""
    scraper = EcommerceScraper(headless=False, wait_time=10)
    
    try:
        # Scrape Zepto
        url = "https://www.zepto.com/"
        items = scraper.scrape_zepto(url)
        
        print(f"\nScraped {len(items)} items from Zepto")
        
        # Save to CSV
        scraper.save_to_csv(items, 'zepto_data.csv')
        
        # Print first few items
        for item in items[:5]:
            print(f"\nItem: {item['Item Name']}")
            print(f"MRP: {item['MRP']}")
            print(f"MOP: {item['MOP']}")
    
    finally:
        scraper.close()


def example_auto_detect():
    """Example: Auto-detect platform from URL"""
    scraper = EcommerceScraper(headless=False, wait_time=10)
    
    try:
        urls = [
            "https://www.swiggy.com/instamart",
            "https://www.zepto.com/",
        ]
        
        all_items = []
        
        for url in urls:
            print(f"\nScraping: {url}")
            items = scraper.scrape(url)  # Auto-detects platform
            all_items.extend(items)
            print(f"Found {len(items)} items")
        
        # Save all items
        scraper.save_to_csv(all_items, 'all_platforms_data.csv')
        print(f"\nTotal items scraped: {len(all_items)}")
    
    finally:
        scraper.close()


if __name__ == "__main__":
    # Uncomment the example you want to run:
    
    # example_swiggy()
    # example_zepto()
    example_auto_detect()

