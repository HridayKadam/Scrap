"""
E-commerce Scraper for Swiggy, Zepto, and Instamart
Extracts: Item Name, MRP, MOP, and Date
Handles dynamic scrolling and lazy loading
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import csv
import json
import re
from datetime import datetime
from typing import List, Dict, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    logger.warning("pandas not available. Excel export will be disabled. Install with: pip install pandas openpyxl")


class EcommerceScraper:
    def __init__(self, headless: bool = False, wait_time: int = 10):
        """
        Initialize the scraper with Chrome WebDriver
        
        Args:
            headless: Run browser in headless mode
            wait_time: Default wait time for elements
        """
        self.wait_time = wait_time
        self.driver = None
        self.setup_driver(headless)
        
    def setup_driver(self, headless: bool):
        """Setup Chrome WebDriver with appropriate options"""
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.maximize_window()
            logger.info("Chrome WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def extract_price(self, text: str) -> str:
        """Extract numeric price from text - improved version"""
        if not text:
            return ""
        text = str(text).strip()
        
        # Remove common currency symbols and text
        text = re.sub(r'[₹$€£,\s]', '', text)
        
        # Try to find price patterns
        # Pattern 1: Simple number (e.g., "50", "99.99")
        price_match = re.search(r'(\d+\.?\d*)', text)
        if price_match:
            price = price_match.group(1)
            # Validate it's a reasonable price (not too large)
            try:
                price_float = float(price)
                if 0 < price_float < 1000000:  # Reasonable price range
                    return price
            except:
                pass
        
        return ""
    
    def extract_all_prices(self, text: str) -> List[str]:
        """Extract all price-like numbers from text"""
        if not text:
            return []
        text = str(text).strip()
        prices = []
        
        # Find all number patterns
        matches = re.findall(r'(\d+\.?\d*)', text)
        for match in matches:
            try:
                price_float = float(match)
                if 0 < price_float < 1000000:
                    prices.append(match)
            except:
                continue
        
        return prices
    
    def scroll_and_load(self, scroll_pause_time: float = 2, max_scrolls: int = 50):
        """
        Scroll page to load dynamic content
        
        Args:
            scroll_pause_time: Time to wait after each scroll
            max_scrolls: Maximum number of scrolls
        """
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        scrolls = 0
        
        logger.info("Starting dynamic scroll to load content...")
        
        while scrolls < max_scrolls:
            # Scroll down
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(scroll_pause_time)
            
            # Calculate new scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                # Try scrolling a bit more
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 1000);")
                time.sleep(1)
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(scroll_pause_time)
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                
                if new_height == last_height:
                    logger.info("No more content to load")
                    break
            
            last_height = new_height
            scrolls += 1
            logger.info(f"Scroll {scrolls}/{max_scrolls} - Height: {new_height}")
        
        # Scroll back to top
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
    
    def scrape_swiggy(self, url: str) -> List[Dict]:
        """
        Scrape Swiggy Instamart
        
        Args:
            url: Swiggy Instamart URL
            
        Returns:
            List of dictionaries with item data
        """
        logger.info(f"Scraping Swiggy: {url}")
        self.driver.get(url)
        time.sleep(5)  # Initial page load
        
        # Scroll to load all products
        self.scroll_and_load(scroll_pause_time=2, max_scrolls=30)
        
        items = []
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            # Wait for product containers to load
            wait = WebDriverWait(self.driver, self.wait_time)
            
            # Try multiple selectors for Swiggy product cards
            product_selectors = [
                "[data-testid*='product']",
                "[class*='ProductCard']",
                "[class*='product-card']",
                "[class*='RestaurantProductCard']",
                "div[class*='ItemCard']",
                "div[class*='item-card']"
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        logger.info(f"Found {len(products)} products using selector: {selector}")
                        break
                except:
                    continue
            
            if not products:
                # Fallback: find all divs that might contain products
                products = self.driver.find_elements(By.CSS_SELECTOR, "div[class*='Card'], div[class*='card']")
                logger.info(f"Using fallback selector, found {len(products)} elements")
            
            logger.info(f"Processing {len(products)} products...")
            
            for idx, product in enumerate(products):
                try:
                    item = {
                        'Item Name': '',
                        'MRP': '',
                        'MOP': '',
                        'Date': current_date,
                        'Platform': 'Swiggy'
                    }
                    
                    # Extract item name
                    name_selectors = [
                        "h1", "h2", "h3", "h4",
                        "[class*='name']",
                        "[class*='Name']",
                        "[class*='title']",
                        "[class*='Title']",
                        "[data-testid*='name']"
                    ]
                    
                    for name_sel in name_selectors:
                        try:
                            name_elem = product.find_element(By.CSS_SELECTOR, name_sel)
                            if name_elem and name_elem.text.strip():
                                item['Item Name'] = name_elem.text.strip()
                                break
                        except:
                            continue
                    
                    # If no name found, get first text element
                    if not item['Item Name']:
                        try:
                            text = product.text.strip()
                            if text:
                                lines = [l.strip() for l in text.split('\n') if l.strip()]
                                if lines:
                                    item['Item Name'] = lines[0][:100]  # Limit length
                        except:
                            pass
                    
                    # Extract MRP - improved extraction
                    product_text = product.text
                    
                    # Method 1: Look for MRP label
                    mrp_patterns = [
                        r'MRP[:\s]*₹?\s*([\d,]+\.?\d*)',
                        r'₹\s*([\d,]+\.?\d*)\s*MRP',
                        r'([\d,]+\.?\d*)\s*MRP',
                        r'MRP[:\s]*([\d,]+\.?\d*)'
                    ]
                    
                    for pattern in mrp_patterns:
                        match = re.search(pattern, product_text, re.IGNORECASE)
                        if match:
                            price = self.extract_price(match.group(1) or match.group(0))
                            if price:
                                item['MRP'] = price
                                break
                    
                    # Method 2: Look for price elements with MRP in class/id
                    if not item['MRP']:
                        price_selectors = [
                            "[class*='mrp']",
                            "[class*='MRP']",
                            "[class*='price']",
                            "[class*='Price']",
                            "[class*='selling']",
                            "[class*='Selling']",
                            "[data-testid*='price']",
                            "[data-testid*='mrp']",
                            "span[class*='price']",
                            "div[class*='price']"
                        ]
                        for price_sel in price_selectors:
                            try:
                                price_elems = product.find_elements(By.CSS_SELECTOR, price_sel)
                                for price_elem in price_elems:
                                    price_text = price_elem.text
                                    if price_text:
                                        price = self.extract_price(price_text)
                                        if price:
                                            item['MRP'] = price
                                            break
                                if item['MRP']:
                                    break
                            except:
                                continue
                    
                    # Method 3: Extract all prices and use the largest one as MRP
                    if not item['MRP']:
                        all_prices = self.extract_all_prices(product_text)
                        if all_prices:
                            # Use the largest price as MRP
                            try:
                                prices_float = [float(p) for p in all_prices]
                                max_price = max(prices_float)
                                item['MRP'] = str(int(max_price) if max_price.is_integer() else max_price)
                            except:
                                if all_prices:
                                    item['MRP'] = all_prices[0]
                    
                    # Extract MOP - improved extraction
                    mop_patterns = [
                        r'MOP[:\s]*₹?\s*([\d,]+\.?\d*)',
                        r'Min[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)',
                        r'Minimum[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)',
                        r'Min[^\d]*₹?\s*([\d,]+\.?\d*)',
                        r'Order[^\d]*Value[^\d]*₹?\s*([\d,]+\.?\d*)'
                    ]
                    
                    for pattern in mop_patterns:
                        match = re.search(pattern, product_text, re.IGNORECASE)
                        if match:
                            price = self.extract_price(match.group(1) or match.group(0))
                            if price:
                                item['MOP'] = price
                                break
                    
                    # If MOP not found, look for MOP elements
                    if not item['MOP']:
                        mop_selectors = [
                            "[class*='mop']",
                            "[class*='MOP']",
                            "[class*='min-order']",
                            "[class*='MinOrder']",
                            "[data-testid*='mop']"
                        ]
                        for mop_sel in mop_selectors:
                            try:
                                mop_elem = product.find_element(By.CSS_SELECTOR, mop_sel)
                                if mop_elem:
                                    mop_text = mop_elem.text
                                    mop = self.extract_price(mop_text)
                                    if mop:
                                        item['MOP'] = mop
                                        break
                            except:
                                continue
                    
                    # Only add if we have at least name or price
                    if item['Item Name'] or item['MRP'] or item['MOP']:
                        items.append(item)
                        if (idx + 1) % 10 == 0:
                            logger.info(f"Processed {idx + 1} items...")
                
                except Exception as e:
                    logger.warning(f"Error processing product {idx}: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(items)} items from Swiggy")
            return items
            
        except Exception as e:
            logger.error(f"Error scraping Swiggy: {e}")
            return items
    
    def scrape_zepto(self, url: str) -> List[Dict]:
        """
        Scrape Zepto
        
        Args:
            url: Zepto URL
            
        Returns:
            List of dictionaries with item data
        """
        logger.info(f"Scraping Zepto: {url}")
        self.driver.get(url)
        time.sleep(5)  # Initial page load
        
        # Scroll to load all products
        self.scroll_and_load(scroll_pause_time=2, max_scrolls=30)
        
        items = []
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            # Try multiple selectors for Zepto product cards
            product_selectors = [
                "[data-testid*='product']",
                "[class*='ProductCard']",
                "[class*='product-card']",
                "[class*='ItemCard']",
                "div[class*='item-card']"
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        logger.info(f"Found {len(products)} products using selector: {selector}")
                        break
                except:
                    continue
            
            if not products:
                products = self.driver.find_elements(By.CSS_SELECTOR, "div[class*='Card'], div[class*='card']")
                logger.info(f"Using fallback selector, found {len(products)} elements")
            
            logger.info(f"Processing {len(products)} products...")
            
            for idx, product in enumerate(products):
                try:
                    item = {
                        'Item Name': '',
                        'MRP': '',
                        'MOP': '',
                        'Date': current_date,
                        'Platform': 'Zepto'
                    }
                    
                    # Extract item name
                    name_selectors = [
                        "h1", "h2", "h3", "h4",
                        "[class*='name']",
                        "[class*='Name']",
                        "[class*='title']",
                        "[class*='Title']"
                    ]
                    
                    for name_sel in name_selectors:
                        try:
                            name_elem = product.find_element(By.CSS_SELECTOR, name_sel)
                            if name_elem and name_elem.text.strip():
                                item['Item Name'] = name_elem.text.strip()
                                break
                        except:
                            continue
                    
                    if not item['Item Name']:
                        try:
                            text = product.text.strip()
                            if text:
                                lines = [l.strip() for l in text.split('\n') if l.strip()]
                                if lines:
                                    item['Item Name'] = lines[0][:100]
                        except:
                            pass
                    
                    # Extract MRP and MOP - improved extraction
                    product_text = product.text
                    
                    # MRP patterns
                    mrp_patterns = [
                        r'MRP[:\s]*₹?\s*([\d,]+\.?\d*)',
                        r'₹\s*([\d,]+\.?\d*)\s*MRP',
                        r'([\d,]+\.?\d*)\s*MRP',
                        r'MRP[:\s]*([\d,]+\.?\d*)'
                    ]
                    
                    for pattern in mrp_patterns:
                        match = re.search(pattern, product_text, re.IGNORECASE)
                        if match:
                            price = self.extract_price(match.group(1) or match.group(0))
                            if price:
                                item['MRP'] = price
                                break
                    
                    # If MRP not found, look for price elements
                    if not item['MRP']:
                        price_selectors = [
                            "[class*='mrp']",
                            "[class*='MRP']",
                            "[class*='price']",
                            "[class*='Price']",
                            "[class*='selling']",
                            "[data-testid*='price']",
                            "span[class*='price']",
                            "div[class*='price']"
                        ]
                        for price_sel in price_selectors:
                            try:
                                price_elems = product.find_elements(By.CSS_SELECTOR, price_sel)
                                for price_elem in price_elems:
                                    price_text = price_elem.text
                                    if price_text:
                                        price = self.extract_price(price_text)
                                        if price:
                                            item['MRP'] = price
                                            break
                                if item['MRP']:
                                    break
                            except:
                                continue
                    
                    # If still no MRP, extract all prices and use largest
                    if not item['MRP']:
                        all_prices = self.extract_all_prices(product_text)
                        if all_prices:
                            try:
                                prices_float = [float(p) for p in all_prices]
                                max_price = max(prices_float)
                                item['MRP'] = str(int(max_price) if max_price.is_integer() else max_price)
                            except:
                                if all_prices:
                                    item['MRP'] = all_prices[0]
                    
                    # MOP patterns
                    mop_patterns = [
                        r'MOP[:\s]*₹?\s*([\d,]+\.?\d*)',
                        r'Min[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)',
                        r'Minimum[^\d]*Order[^\d]*₹?\s*([\d,]+\.?\d*)',
                        r'Min[^\d]*₹?\s*([\d,]+\.?\d*)'
                    ]
                    
                    for pattern in mop_patterns:
                        match = re.search(pattern, product_text, re.IGNORECASE)
                        if match:
                            price = self.extract_price(match.group(1) or match.group(0))
                            if price:
                                item['MOP'] = price
                                break
                    
                    # If MOP not found, look for MOP elements
                    if not item['MOP']:
                        mop_selectors = [
                            "[class*='mop']",
                            "[class*='MOP']",
                            "[class*='min-order']",
                            "[data-testid*='mop']"
                        ]
                        for mop_sel in mop_selectors:
                            try:
                                mop_elem = product.find_element(By.CSS_SELECTOR, mop_sel)
                                if mop_elem:
                                    mop_text = mop_elem.text
                                    mop = self.extract_price(mop_text)
                                    if mop:
                                        item['MOP'] = mop
                                        break
                            except:
                                continue
                    
                    if item['Item Name'] or item['MRP'] or item['MOP']:
                        items.append(item)
                        if (idx + 1) % 10 == 0:
                            logger.info(f"Processed {idx + 1} items...")
                
                except Exception as e:
                    logger.warning(f"Error processing product {idx}: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(items)} items from Zepto")
            return items
            
        except Exception as e:
            logger.error(f"Error scraping Zepto: {e}")
            return items
    
    def scrape_instamart(self, url: str) -> List[Dict]:
        """
        Scrape Swiggy Instamart (separate from main Swiggy)
        
        Args:
            url: Instamart URL
            
        Returns:
            List of dictionaries with item data
        """
        # Instamart is part of Swiggy, so use similar logic
        return self.scrape_swiggy(url)
    
    def scrape(self, url: str) -> List[Dict]:
        """
        Auto-detect platform and scrape
        
        Args:
            url: URL to scrape
            
        Returns:
            List of dictionaries with item data
        """
        url_lower = url.lower()
        
        if 'zepto' in url_lower:
            return self.scrape_zepto(url)
        elif 'instamart' in url_lower or 'swiggy' in url_lower:
            return self.scrape_instamart(url)
        else:
            logger.warning(f"Unknown platform for URL: {url}")
            logger.info("Trying generic scraping...")
            return self.scrape_swiggy(url)  # Fallback
    
    def save_to_csv(self, items: List[Dict], filename: str = 'scraped_data.csv'):
        """Save scraped data to CSV file"""
        if not items:
            logger.warning("No items to save")
            return
        
        fieldnames = ['Item Name', 'MRP', 'MOP', 'Date', 'Platform']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(items)
            logger.info(f"Data saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
    
    def save_to_json(self, items: List[Dict], filename: str = 'scraped_data.json'):
        """Save scraped data to JSON file"""
        if not items:
            logger.warning("No items to save")
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(items, jsonfile, indent=2, ensure_ascii=False)
            logger.info(f"Data saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
    
    def save_to_excel(self, items: List[Dict], filename: str = 'scraped_data.xlsx'):
        """Save scraped data to Excel file"""
        if not items:
            logger.warning("No items to save")
            return
        
        if not PANDAS_AVAILABLE:
            logger.error("pandas not available. Install with: pip install pandas openpyxl")
            return
        
        try:
            df = pd.DataFrame(items)
            # Ensure proper column order
            columns = ['Item Name', 'MRP', 'MOP', 'Date', 'Platform']
            df = df.reindex(columns=columns)
            df.to_excel(filename, index=False, engine='openpyxl')
            logger.info(f"Data saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving to Excel: {e}")
    
    def print_table(self, items: List[Dict], max_rows: int = 20):
        """Print data in a formatted table"""
        if not items:
            print("No items to display")
            return
        
        if PANDAS_AVAILABLE:
            try:
                df = pd.DataFrame(items)
                columns = ['Item Name', 'MRP', 'MOP', 'Date', 'Platform']
                df = df.reindex(columns=columns)
                print("\n" + "="*80)
                print("SCRAPED DATA TABLE")
                print("="*80)
                print(df.head(max_rows).to_string(index=False))
                if len(items) > max_rows:
                    print(f"\n... and {len(items) - max_rows} more rows")
                print("="*80)
            except Exception as e:
                logger.warning(f"Error displaying table: {e}")
        else:
            # Simple text table
            print("\n" + "="*100)
            print(f"{'Item Name':<40} {'MRP':<15} {'MOP':<15} {'Date':<12} {'Platform':<10}")
            print("="*100)
            for item in items[:max_rows]:
                name = item.get('Item Name', '')[:38]
                mrp = item.get('MRP', '')
                mop = item.get('MOP', '')
                date = item.get('Date', '')
                platform = item.get('Platform', '')
                print(f"{name:<40} {mrp:<15} {mop:<15} {date:<12} {platform:<10}")
            if len(items) > max_rows:
                print(f"\n... and {len(items) - max_rows} more rows")
            print("="*100)
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")


def main():
    """Main function to run the scraper"""
    # Example URLs - replace with actual URLs
    urls = [
        "https://www.swiggy.com/instamart",  # Swiggy Instamart
        "https://www.zepto.com/",  # Zepto
        # Add more URLs as needed
    ]
    
    scraper = EcommerceScraper(headless=False, wait_time=10)
    
    try:
        all_items = []
        
        for url in urls:
            logger.info(f"\n{'='*50}")
            logger.info(f"Scraping: {url}")
            logger.info(f"{'='*50}\n")
            
            items = scraper.scrape(url)
            all_items.extend(items)
            
            # Save individual platform data
            platform = items[0]['Platform'] if items else 'unknown'
            scraper.save_to_csv(items, f'{platform}_data.csv')
            scraper.save_to_json(items, f'{platform}_data.json')
        
        # Save combined data
        if all_items:
            scraper.save_to_csv(all_items, 'all_scraped_data.csv')
            scraper.save_to_json(all_items, 'all_scraped_data.json')
            scraper.save_to_excel(all_items, 'all_scraped_data.xlsx')
            
            # Print table preview
            scraper.print_table(all_items, max_rows=20)
            
            logger.info(f"\nTotal items scraped: {len(all_items)}")
            logger.info(f"Files saved:")
            logger.info(f"  - all_scraped_data.csv")
            logger.info(f"  - all_scraped_data.json")
            logger.info(f"  - all_scraped_data.xlsx")
    
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
    except Exception as e:
        logger.error(f"Error in main: {e}")
    finally:
        scraper.close()


if __name__ == "__main__":
    main()

