# Ontario Restaurant Scraper 🍽️

A Python script that scrapes Google Maps to find restaurants across Ontario, Canada with 100 or fewer reviews. Perfect for discovering small, mom-and-pop restaurants!

Uses **undetected-chromedriver** to bypass Google's bot detection.

## Features

- ✅ **Province-wide coverage** - Searches 30+ cities across Ontario
- ✅ **Filters by review count** - Only restaurants with ≤100 reviews
- ✅ **Comprehensive data** - Extracts name, address, phone, hours, and email (when available)
- ✅ **CSV export** - Easy-to-use spreadsheet format
- ✅ **Smart scraping** - Rate limiting and duplicate detection
- ✅ **Stealth mode** - Uses undetected-chromedriver to avoid bot detection
- ✅ **100% Free** - No API keys required

## Installation

### 1. Install Python
Make sure you have Python 3.8 or higher installed:
```bash
python3 --version
```

### 2. Install Chrome Browser
Make sure you have Google Chrome installed on your system. Download from: https://www.google.com/chrome/

### 3. Clone or Download this Repository
```bash
cd Money-Script
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

The script uses `undetected-chromedriver` which automatically downloads the correct ChromeDriver version.

## Usage

### ⚠️ Important: First Run
When you first run the script, the browser will open. **DO NOT close it manually** - let the script control the browser. If Google detects automation and blocks you, wait a few hours or try a different network/VPN before retrying.

### Basic Usage
Run the scraper with default settings (searches first 10 cities):
```bash
python3 restaurant_scraper.py
```

### Configuration
Edit the variables at the bottom of `restaurant_scraper.py`:

```python
# Configuration
MAX_REVIEWS = 100  # Only scrape restaurants with this many reviews or less
MAX_CITIES = 10    # Number of cities to search (set to None for all cities)
```

**Options:**
- `MAX_REVIEWS`: Change this to filter by different review counts (e.g., 50, 150)
- `MAX_CITIES`:
  - Set to `10` for faster testing (searches 10 cities)
  - Set to `None` to search all 30 cities (province-wide, takes longer)

### Output

The script creates a CSV file with a timestamp:
```
ontario_restaurants_20231116_143052.csv
```

It also creates a partial save file during scraping to preserve progress:
```
ontario_restaurants_partial.csv
```

### CSV Columns

| Column | Description |
|--------|-------------|
| `name` | Restaurant name |
| `city` | City in Ontario |
| `address` | Full street address |
| `phone` | Phone number |
| `hours` | Operating hours |
| `email` | Email address (rarely available) |
| `review_count` | Number of Google reviews |
| `rating` | Star rating (e.g., 4.5) |

## How It Works

1. **City Search**: Loops through major Ontario cities
2. **Google Maps Query**: Searches "restaurants in [City] Ontario Canada"
3. **Scroll & Load**: Scrolls through results to load more restaurants
4. **Filter**: Checks review count before extracting details
5. **Extract Details**: Clicks each restaurant to get full information
6. **Duplicate Check**: Ensures no restaurant is added twice
7. **Export**: Saves all data to CSV

## Tips & Tricks

### Speed vs Coverage
- **Fast run** (testing): Set `MAX_CITIES = 3`
- **Medium run**: Set `MAX_CITIES = 10`
- **Full province**: Set `MAX_CITIES = None` (takes several hours)

### Headless Mode
To run without seeing the browser window, edit line 67 in the script:
```python
options.add_argument('--headless')  # Add this line
```

### Adjusting Delays
To scrape faster (riskier) or slower (safer), modify line 31:
```python
def __init__(self, max_reviews=100, delay_range=(4, 7)):  # (min, max) seconds
```

### Cities Searched
The script searches these Ontario cities by default:
- Toronto, Ottawa, Mississauga, Brampton, Hamilton
- London, Markham, Vaughan, Kitchener, Windsor
- Richmond Hill, Oakville, Burlington, Oshawa, Barrie
- St. Catharines, Cambridge, Waterloo, Guelph, Kingston
- Whitby, Sudbury, Thunder Bay, Peterborough, Niagara Falls
- Sarnia, Sault Ste. Marie, Brantford, Belleville, Cornwall

You can edit the `ONTARIO_CITIES` list in the script to add or remove cities.

## Troubleshooting

### "TargetClosedError" or browser closes immediately
The script now uses `undetected-chromedriver` which is much better at avoiding detection. If you still have issues:
- **Don't close the browser window manually** - let the script control it
- **Wait a few hours before retrying** - Google may have temporarily flagged your IP
- **Use a VPN or different network** - switch to a different IP address
- **Reduce scraping speed** - increase delay range to `(5, 10)` in line 31
- **Try fewer cities first** - set `MAX_CITIES = 1` to test

### "Chrome not found" or driver errors
Make sure Google Chrome is installed:
- Download from: https://www.google.com/chrome/
- The script will automatically download the matching ChromeDriver version

### "No results loaded"
- Google Maps may have changed their layout
- Try increasing the timeout in the script
- Check your internet connection
- Wait a few minutes and try again (might be rate-limited)

### Script crashes/freezes
- Reduce `MAX_CITIES` to a smaller number
- Increase delay times in the script (line 31: `delay_range=(5, 10)`)
- Make sure you're not manually interacting with the browser
- Check if you're being blocked by Google (CAPTCHA in browser)

### Very few results
- Some small towns may not have many restaurants with <100 reviews
- Try increasing `MAX_REVIEWS` to 200 or higher
- The script may need to scroll more times (edit line 104)
- Try different cities with more restaurants

## Important Notes

⚠️ **Legal Disclaimer**: Web scraping Google Maps is against their Terms of Service. This script is for educational purposes only. Use at your own risk.

⚠️ **Rate Limiting**: The script includes delays to be respectful. Google may block your IP if you scrape too aggressively.

⚠️ **Data Accuracy**: Information is pulled from public Google Maps listings. Always verify contact details before use.

## Advanced Customization

### Search Different Locations
Edit the `ONTARIO_CITIES` list (line 20) to search different areas:
```python
ONTARIO_CITIES = [
    "Your City", "Another City", "Small Town"
]
```

### Change Search Query
Modify line 76 to search for specific restaurant types:
```python
search_query = f"italian restaurants in {city} Ontario Canada"
```

### Extract More Data
Add more extraction code in the `extract_restaurant_details()` method (starting at line 164).

## Support

If you encounter issues:
1. Make sure all dependencies are installed
2. Check that Chromium browser is installed via Playwright
3. Try running with fewer cities first
4. Verify your Python version is 3.8+

## License

MIT License - Feel free to modify and use as needed!

---

**Happy Restaurant Hunting! 🔍🍕**
