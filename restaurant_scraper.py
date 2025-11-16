#!/usr/bin/env python3
"""
Ontario Restaurant Scraper
Scrapes Google Maps for restaurants in Ontario, Canada with ≤100 reviews
Exports data to CSV file
"""

import csv
import time
import re
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import random

# Major cities and towns across Ontario for province-wide coverage
ONTARIO_CITIES = [
    "Toronto", "Ottawa", "Mississauga", "Brampton", "Hamilton",
    "London", "Markham", "Vaughan", "Kitchener", "Windsor",
    "Richmond Hill", "Oakville", "Burlington", "Oshawa", "Barrie",
    "St. Catharines", "Cambridge", "Waterloo", "Guelph", "Kingston",
    "Whitby", "Sudbury", "Thunder Bay", "Peterborough", "Niagara Falls",
    "Sarnia", "Sault Ste. Marie", "Brantford", "Belleville", "Cornwall"
]

class RestaurantScraper:
    def __init__(self, max_reviews=100, delay_range=(3, 6)):
        self.max_reviews = max_reviews
        self.delay_range = delay_range
        self.restaurants = []
        self.seen_names = set()  # Avoid duplicates

    def random_delay(self):
        """Add random delay to avoid detection"""
        time.sleep(random.uniform(*self.delay_range))

    def extract_review_count(self, text):
        """Extract review count from text like '45 reviews' or '(45)'"""
        if not text:
            return None

        # Try to find numbers in the text
        match = re.search(r'(\d+)\s*(?:review|rating)', text.lower())
        if match:
            return int(match.group(1))

        # Try parentheses format: (45)
        match = re.search(r'\((\d+)\)', text)
        if match:
            return int(match.group(1))

        return None

    def scrape_city(self, city, browser):
        """Scrape restaurants from a specific city"""
        print(f"\n{'='*60}")
        print(f"Searching restaurants in {city}, Ontario...")
        print(f"{'='*60}")

        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            locale='en-CA',
            timezone_id='America/Toronto'
        )
        page = context.new_page()

        # Inject script to remove automation detection
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });

            // Remove Playwright-specific properties
            delete navigator.__proto__.webdriver;
        """)

        try:
            # Search for restaurants in the city
            search_query = f"restaurants in {city} Ontario Canada"
            url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"

            print(f"Loading Google Maps for {city}...")
            try:
                page.goto(url, wait_until='domcontentloaded', timeout=60000)
                time.sleep(3)  # Give more time for page to fully load
            except PlaywrightTimeout:
                print(f"⚠️  Timeout loading page for {city}")
                return
            except Exception as e:
                print(f"⚠️  Error loading page for {city}: {str(e)}")
                return

            # Wait for results to load
            try:
                page.wait_for_selector('div[role="feed"]', timeout=15000)
            except PlaywrightTimeout:
                print(f"⚠️  No results loaded for {city}")
                return
            except Exception as e:
                print(f"⚠️  Error waiting for results: {str(e)}")
                return

            # Scroll to load more results
            print(f"Loading restaurant listings...")
            results_panel = page.query_selector('div[role="feed"]')

            if not results_panel:
                print(f"⚠️  Could not find results panel for {city}")
                return

            # Scroll multiple times to load more results
            for scroll_num in range(5):
                page.evaluate('''
                    (selector) => {
                        const el = document.querySelector(selector);
                        if (el) el.scrollTop = el.scrollHeight;
                    }
                ''', 'div[role="feed"]')
                time.sleep(2)

            # Get all restaurant links
            restaurant_links = page.query_selector_all('a[href*="/maps/place/"]')
            print(f"Found {len(restaurant_links)} restaurant listings in {city}")

            city_count = 0

            for idx, link in enumerate(restaurant_links[:50], 1):  # Limit to first 50 per city
                try:
                    # Get the restaurant name from the link
                    name_elem = link.query_selector('div.fontHeadlineSmall')
                    if not name_elem:
                        continue

                    name = name_elem.inner_text().strip()

                    # Skip if we've already seen this restaurant
                    if name in self.seen_names:
                        continue

                    # Check review count before clicking
                    parent = link.query_selector('..')
                    review_info = parent.inner_text() if parent else ""

                    review_count = self.extract_review_count(review_info)

                    # Skip if review count is too high
                    if review_count and review_count > self.max_reviews:
                        continue

                    # Click to open details
                    print(f"  [{idx}] Checking: {name}")
                    link.click()
                    time.sleep(2)

                    # Extract details
                    restaurant_data = self.extract_restaurant_details(page, name, city)

                    if restaurant_data and restaurant_data['review_count'] <= self.max_reviews:
                        self.restaurants.append(restaurant_data)
                        self.seen_names.add(name)
                        city_count += 1
                        print(f"      ✓ Added: {name} ({restaurant_data['review_count']} reviews)")

                    # Go back to list
                    try:
                        page.go_back(wait_until='domcontentloaded', timeout=10000)
                        time.sleep(1)
                    except:
                        # If go_back fails, reload the search page
                        page.goto(url, wait_until='domcontentloaded', timeout=30000)
                        time.sleep(2)

                except Exception as e:
                    print(f"      ✗ Error processing restaurant: {str(e)}")
                    # Try to return to search results
                    try:
                        page.goto(url, wait_until='domcontentloaded', timeout=30000)
                        time.sleep(1)
                    except:
                        pass
                    continue

            print(f"\n✓ Completed {city}: Found {city_count} restaurants with ≤{self.max_reviews} reviews")

        except Exception as e:
            print(f"✗ Error scraping {city}: {str(e)}")

        finally:
            context.close()

    def extract_restaurant_details(self, page, name, city):
        """Extract detailed information from restaurant page"""
        try:
            data = {
                'name': name,
                'city': city,
                'address': '',
                'phone': '',
                'hours': '',
                'email': '',
                'review_count': 0,
                'rating': ''
            }

            # Wait for details to load
            time.sleep(1)

            # Extract rating and review count
            try:
                rating_elem = page.query_selector('div.fontDisplayLarge')
                if rating_elem:
                    data['rating'] = rating_elem.inner_text().strip()
            except:
                pass

            # Review count
            try:
                review_elem = page.query_selector('button[aria-label*="review"]')
                if review_elem:
                    aria_label = review_elem.get_attribute('aria-label')
                    count = self.extract_review_count(aria_label)
                    if count:
                        data['review_count'] = count
            except:
                pass

            # Address
            try:
                address_button = page.query_selector('button[data-item-id="address"]')
                if address_button:
                    addr_text = address_button.inner_text().strip()
                    # Remove "Address" label if present
                    data['address'] = addr_text.replace('Address\n', '').strip()
            except:
                pass

            # Phone
            try:
                phone_button = page.query_selector('button[data-item-id*="phone"]')
                if phone_button:
                    phone_text = phone_button.inner_text().strip()
                    # Extract phone number
                    phone_match = re.search(r'[\+\d][\d\s\-\(\)]+', phone_text)
                    if phone_match:
                        data['phone'] = phone_match.group(0).strip()
            except:
                pass

            # Hours
            try:
                hours_button = page.query_selector('button[data-item-id*="oh"]')
                if hours_button:
                    hours_button.click()
                    time.sleep(0.5)
                    hours_table = page.query_selector('table.eK4R0e')
                    if hours_table:
                        hours_text = hours_table.inner_text().strip()
                        # Compress to single line
                        data['hours'] = hours_text.replace('\n', '; ')
                    # Close hours popup
                    page.keyboard.press('Escape')
                    time.sleep(0.3)
            except:
                pass

            # Website (to potentially find email)
            try:
                website_link = page.query_selector('a[data-item-id="authority"]')
                if website_link:
                    website_url = website_link.get_attribute('href')
                    # Check page text for email
                    page_text = page.inner_text()
                    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', page_text)
                    if email_match:
                        data['email'] = email_match.group(0)
            except:
                pass

            return data

        except Exception as e:
            print(f"      Error extracting details: {str(e)}")
            return None

    def save_to_csv(self, filename=None):
        """Save scraped data to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ontario_restaurants_{timestamp}.csv"

        if not self.restaurants:
            print("\n⚠️  No restaurants to save!")
            return

        fieldnames = ['name', 'city', 'address', 'phone', 'hours', 'email', 'review_count', 'rating']

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.restaurants)

        print(f"\n{'='*60}")
        print(f"✓ Successfully saved {len(self.restaurants)} restaurants to {filename}")
        print(f"{'='*60}")

    def run(self, cities=None, max_cities=None):
        """Main scraping process"""
        if cities is None:
            cities = ONTARIO_CITIES

        if max_cities:
            cities = cities[:max_cities]

        print(f"\n{'#'*60}")
        print(f"# Ontario Restaurant Scraper")
        print(f"# Max reviews: {self.max_reviews}")
        print(f"# Cities to search: {len(cities)}")
        print(f"{'#'*60}")

        with sync_playwright() as p:
            print("\nLaunching browser...")

            # Launch browser with anti-detection arguments
            browser = p.chromium.launch(
                headless=False,  # Set to True for headless mode
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process',
                    '--disable-site-isolation-trials'
                ]
            )

            try:
                for city in cities:
                    try:
                        self.scrape_city(city, browser)
                    except Exception as e:
                        print(f"⚠️  Failed to scrape {city}: {str(e)}")
                        print("Continuing to next city...")
                        continue

                    self.random_delay()

                    # Save progress periodically
                    if len(self.restaurants) > 0 and len(self.restaurants) % 20 == 0:
                        self.save_to_csv(f"ontario_restaurants_partial.csv")

            except KeyboardInterrupt:
                print("\n\n⚠️  Scraping interrupted by user")
            finally:
                print("\nClosing browser...")
                browser.close()

        # Final save
        self.save_to_csv()


if __name__ == "__main__":
    # Configuration
    MAX_REVIEWS = 100  # Only scrape restaurants with this many reviews or less
    MAX_CITIES = 10    # Number of cities to search (set to None for all cities)

    scraper = RestaurantScraper(max_reviews=MAX_REVIEWS)
    scraper.run(max_cities=MAX_CITIES)
