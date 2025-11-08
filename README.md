# E-commerce Scraper for Swiggy, Zepto, and Instamart

A Python + Selenium script that scrapes product data (Item Name, MRP, MOP, Date) from Swiggy Instamart, Zepto, and Instamart with support for dynamic scrolling.

## Features

- ✅ **Dynamic Scrolling**: Automatically scrolls to load all products
- ✅ **Multi-Platform Support**: Works with Swiggy, Zepto, and Instamart
- ✅ **Data Extraction**: Extracts Item Name, MRP (Maximum Retail Price), MOP (Maximum Order Price), and Date
- ✅ **Multiple Output Formats**: Saves data to CSV, JSON, and Excel
- ✅ **Error Handling**: Robust error handling and logging
- ✅ **Auto-Detection**: Automatically detects platform from URL

## Installation

1. **Install Python** (3.7 or higher)

2. **Install Chrome Browser** (required for Selenium)

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Install ChromeDriver**:
   - Option 1: Download from https://chromedriver.chromium.org/ and add to PATH
   - Option 2: Use webdriver-manager (automatically downloads):
   ```bash
   pip install webdriver-manager
   ```

## Usage

### Basic Usage

```python
from scraper import EcommerceScraper

# Initialize scraper
scraper = EcommerceScraper(headless=False, wait_time=10)

# Scrape a URL (auto-detects platform)
items = scraper.scrape("https://www.swiggy.com/instamart")

# Save to CSV
scraper.save_to_csv(items, 'output.csv')

# Save to JSON
scraper.save_to_json(items, 'output.json')

# Save to Excel
scraper.save_to_excel(items, 'output.xlsx')

# Print table preview
scraper.print_table(items)

# Close browser
scraper.close()
```

### Run the Script

```bash
python scraper.py
```

Edit the `urls` list in `main()` function with your target URLs.

### Platform-Specific Methods

```python
# Scrape Swiggy
items = scraper.scrape_swiggy("https://www.swiggy.com/instamart")

# Scrape Zepto
items = scraper.scrape_zepto("https://www.zepto.com/")

# Scrape Instamart
items = scraper.scrape_instamart("https://www.swiggy.com/instamart")
```

## Configuration

### Headless Mode

Run browser in background (no GUI):

```python
scraper = EcommerceScraper(headless=True)
```

### Adjust Wait Times

```python
scraper = EcommerceScraper(wait_time=15)  # Wait up to 15 seconds for elements
```

### Adjust Scroll Settings

Modify `scroll_and_load()` parameters in the platform-specific methods:

```python
self.scroll_and_load(scroll_pause_time=3, max_scrolls=50)
```

## Output Format

The script extracts the following fields:

- **Item Name**: Product name
- **MRP**: Maximum Retail Price
- **MOP**: Maximum Order Price (minimum order value)
- **Date**: Scraping date (YYYY-MM-DD format)
- **Platform**: Source platform (Swiggy/Zepto/Instamart)

### CSV Output Example

```csv
Item Name,MRP,MOP,Date,Platform
Milk 1L,50,100,2024-01-15,Swiggy
Bread,30,100,2024-01-15,Swiggy
```

### JSON Output Example

```json
[
  {
    "Item Name": "Milk 1L",
    "MRP": "50",
    "MOP": "100",
    "Date": "2024-01-15",
    "Platform": "Swiggy"
  }
]
```

## Troubleshooting

### ChromeDriver Issues

If you get ChromeDriver errors:
1. Make sure Chrome browser is installed
2. Download matching ChromeDriver version from https://chromedriver.chromium.org/
3. Add ChromeDriver to your system PATH

### No Products Found

- Check if the website structure has changed
- Increase `wait_time` parameter
- Try running in non-headless mode to see what's happening
- Check if the website requires login

### Slow Scraping

- Reduce `max_scrolls` if you don't need all products
- Increase `scroll_pause_time` if content loads slowly
- Use headless mode for faster execution

## Notes

- ⚠️ **Rate Limiting**: Be respectful with scraping frequency to avoid being blocked
- ⚠️ **Terms of Service**: Make sure scraping is allowed by the website's ToS
- ⚠️ **Website Changes**: Selectors may need updates if websites change their structure
- ✅ **Dynamic Content**: Handles lazy-loaded content and infinite scroll

## License

This script is for educational purposes. Use responsibly and in accordance with website terms of service.

