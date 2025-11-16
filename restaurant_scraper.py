#!/usr/bin/env python3
"""
Ontario Restaurant Scraper
Scrapes Google Maps for restaurants in Ontario, Canada with ≤100 reviews
Exports data to CSV file
Uses undetected-chromedriver for better stealth
"""

import csv
import time
import re
from datetime import datetime
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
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
    def __init__(self, max_reviews=100, delay_range=(4, 7)):
        self.max_reviews = max_reviews
        self.delay_range = delay_range
        self.restaurants = []
        self.seen_names = set()  # Avoid duplicates
        self.driver = None

    def random_delay(self):
        """Add random delay to avoid detection"""
        time.sleep(random.uniform(*self.delay_range))

    def short_delay(self):
        """Short random delay for quick actions"""
        time.sleep(random.uniform(1, 2))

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

    def init_driver(self):
        """Initialize undetected Chrome driver"""
        print("Initializing browser...")
        options = uc.ChromeOptions()
        options.add_argument('--start-maximized')
        options.add_argument('--disable-blink-features=AutomationControlled')

        # Create driver with undetected-chromedriver
        self.driver = uc.Chrome(options=options, version_main=None)
        self.driver.implicitly_wait(10)
        print("✓ Browser ready")

    def scrape_city(self, city):
        """Scrape restaurants from a specific city"""
        print(f"\n{'='*60}")
        print(f"Searching restaurants in {city}, Ontario...")
        print(f"{'='*60}")

        try:
            # Search for restaurants in the city
            search_query = f"restaurants in {city} Ontario Canada"
            url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"

            print(f"Loading Google Maps for {city}...")
            self.driver.get(url)
            self.random_delay()

            # Wait for results to load
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="feed"]'))
                )
            except TimeoutException:
                print(f"⚠️  No results loaded for {city}")
                return

            # Scroll to load more results
            print(f"Loading restaurant listings...")
            results_panel = self.driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')

            # Scroll multiple times to load more results
            for scroll_num in range(5):
                self.driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight', results_panel)
                time.sleep(2)

            # Get all restaurant links
            restaurant_elements = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="/maps/place/"]')
            print(f"Found {len(restaurant_elements)} restaurant listings in {city}")

            city_count = 0
            processed = 0

            # Process each restaurant
            for idx in range(min(len(restaurant_elements), 50)):  # Limit to first 50 per city
                try:
                    # Re-fetch elements to avoid stale references
                    restaurant_elements = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="/maps/place/"]')
                    if idx >= len(restaurant_elements):
                        break

                    link = restaurant_elements[idx]

                    # Get the restaurant name
                    try:
                        name_elem = link.find_element(By.CSS_SELECTOR, 'div.fontHeadlineSmall')
                        name = name_elem.text.strip()
                    except:
                        continue

                    # Skip if we've already seen this restaurant
                    if name in self.seen_names:
                        continue

                    # Check review count before clicking
                    try:
                        parent = link.find_element(By.XPATH, '..')
                        review_info = parent.text
                        review_count = self.extract_review_count(review_info)

                        # Skip if review count is too high
                        if review_count and review_count > self.max_reviews:
                            continue
                    except:
                        pass

                    # Click to open details
                    print(f"  [{idx + 1}] Checking: {name}")
                    processed += 1

                    # Scroll element into view and click
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", link)
                    self.short_delay()
                    link.click()
                    time.sleep(2)

                    # Extract details
                    restaurant_data = self.extract_restaurant_details(name, city)

                    if restaurant_data and restaurant_data['review_count'] <= self.max_reviews:
                        self.restaurants.append(restaurant_data)
                        self.seen_names.add(name)
                        city_count += 1
                        print(f"      ✓ Added: {name} ({restaurant_data['review_count']} reviews)")
                    elif restaurant_data and restaurant_data['review_count'] > self.max_reviews:
                        print(f"      ⊘ Skipped: {name} ({restaurant_data['review_count']} reviews - too many)")

                    # Go back to list
                    try:
                        self.driver.back()
                        time.sleep(1.5)
                    except:
                        # If back fails, reload the search page
                        self.driver.get(url)
                        time.sleep(2)

                except Exception as e:
                    print(f"      ✗ Error processing restaurant: {str(e)}")
                    # Try to return to search results
                    try:
                        self.driver.get(url)
                        time.sleep(1.5)
                    except:
                        pass
                    continue

            print(f"\n✓ Completed {city}: Found {city_count} restaurants with ≤{self.max_reviews} reviews (checked {processed} restaurants)")

        except Exception as e:
            print(f"✗ Error scraping {city}: {str(e)}")

    def extract_restaurant_details(self, name, city):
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

            # Wait a moment for details to load
            time.sleep(1)

            # Extract rating
            try:
                rating_elem = self.driver.find_element(By.CSS_SELECTOR, 'div.fontDisplayLarge')
                data['rating'] = rating_elem.text.strip()
            except:
                pass

            # Review count
            try:
                review_elem = self.driver.find_element(By.CSS_SELECTOR, 'button[aria-label*="review"]')
                aria_label = review_elem.get_attribute('aria-label')
                count = self.extract_review_count(aria_label)
                if count:
                    data['review_count'] = count
            except:
                # Try alternative selector
                try:
                    review_text = self.driver.find_element(By.CSS_SELECTOR, 'div.fontBodyMedium').text
                    count = self.extract_review_count(review_text)
                    if count:
                        data['review_count'] = count
                except:
                    pass

            # Address
            try:
                address_button = self.driver.find_element(By.CSS_SELECTOR, 'button[data-item-id="address"]')
                addr_text = address_button.text.strip()
                # Remove "Address" label if present
                data['address'] = addr_text.replace('Address\n', '').strip()
            except:
                pass

            # Phone
            try:
                phone_button = self.driver.find_element(By.CSS_SELECTOR, 'button[data-item-id*="phone"]')
                phone_text = phone_button.text.strip()
                # Extract phone number
                phone_match = re.search(r'[\+\d][\d\s\-\(\)]+', phone_text)
                if phone_match:
                    data['phone'] = phone_match.group(0).strip()
            except:
                pass

            # Hours
            try:
                hours_button = self.driver.find_element(By.CSS_SELECTOR, 'button[data-item-id*="oh"]')
                hours_button.click()
                time.sleep(0.5)
                hours_table = self.driver.find_element(By.CSS_SELECTOR, 'table')
                hours_text = hours_table.text.strip()
                # Compress to single line
                data['hours'] = hours_text.replace('\n', '; ')
                # Close hours popup
                self.driver.find_element(By.TAG_NAME, 'body').click()
                time.sleep(0.3)
            except:
                pass

            # Try to find email in page text
            try:
                page_text = self.driver.find_element(By.TAG_NAME, 'body').text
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
        print(f"{'#'*60}\n")

        try:
            self.init_driver()

            for city in cities:
                try:
                    self.scrape_city(city)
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
            if self.driver:
                print("\nClosing browser...")
                self.driver.quit()

        # Final save
        self.save_to_csv()


if __name__ == "__main__":
    # Configuration
    MAX_REVIEWS = 100  # Only scrape restaurants with this many reviews or less
    MAX_CITIES = 10    # Number of cities to search (set to None for all cities)

    scraper = RestaurantScraper(max_reviews=MAX_REVIEWS)
    scraper.run(max_cities=MAX_CITIES)
