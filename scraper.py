import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import time
import random
import os

class KupujemProdajemScraper:
    def __init__(self):
        self.base_url = "https://kupujemprodajem.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.existing_listings = set()  # Store URLs of existing listings

    def load_existing_listings(self, filename):
        """Load existing listings from a JSON file to prevent duplicates"""
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Store URLs of existing listings
                    self.existing_listings = {item['url'] for item in data}
                    return data
            except Exception as e:
                print(f"Error loading existing listings: {e}")
                return []
        return []

    def get_page_content(self, url):
        """Fetch page content with error handling and retries"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.session.get(url)
                response.raise_for_status()
                return response.text
            except requests.RequestException as e:
                if attempt == max_retries - 1:
                    print(f"Failed to fetch {url} after {max_retries} attempts: {e}")
                    return None
                time.sleep(random.uniform(2, 5))  # Random delay between retries

    def parse_listing(self, html):
        """Parse the HTML content of a listing page"""
        soup = BeautifulSoup(html, 'html.parser')
        listings = []
        
        # Find all items with the specific class name
        items = soup.find_all('article', class_='AdItem_adHolder__CWcMj')
        
        for item in items:
            try:
                # Get description
                desc_holder = item.find('div', class_='AdItem_adTextHolder__IeBUj')
                title = desc_holder.find('div', class_='AdItem_name__Knlo6').text.strip()
                description = desc_holder.find('p').text.strip() if desc_holder.find('p') else ''

                # Get price
                price_element = item.find('div', class_='AdItem_price__SkT1P')
                price = price_element.text.strip() if price_element else 'N/A'

                # Get location
                location_element = item.find('div', class_='AdItem_originAndPromoLocation__PmiaP')
                location = location_element.find('p').text.strip() if location_element and location_element.find('p') else 'N/A'

                # Get link
                link_element = item.find('a', class_='Link_link__2iGTE')
                link = self.base_url + link_element['href'] if link_element else 'N/A'

                # Skip if this listing URL already exists
                if link in self.existing_listings:
                    print(f"Skipping duplicate listing: {title}")
                    continue

                # Get view count and favorites
                view_count = 'N/A'
                favorites = 'N/A'
                counts = item.find_all('span', class_='AdItem_count__pO9LE')
                if len(counts) >= 2:
                    view_count = counts[0].text.strip()
                    favorites = counts[1].text.strip()

                # Get posting status
                status_element = item.find('div', class_='AdItem_postedStatus__D_9uE')
                posted_status = status_element.find('p').text.strip() if status_element and status_element.find('p') else 'N/A'

                listing = {
                    'title': title,
                    'description': description,
                    'price': price,
                    'location': location,
                    'url': link,
                    'views': view_count,
                    'favorites': favorites,
                    'posted': posted_status,
                    'date_scraped': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                listings.append(listing)
                # Add the URL to our set of existing listings
                self.existing_listings.add(link)
            except Exception as e:
                print(f"Error parsing listing: {e}")
                continue
        
        return listings

    def get_next_page_url(self, html):
        """Extract the next page URL if it exists"""
        soup = BeautifulSoup(html, 'html.parser')
        next_button = soup.find('li', class_='Pagination_next__Fqk3q')
        if next_button and next_button.find('a'):
            return self.base_url + next_button.find('a')['href']
        return None

    def save_to_json(self, listings, existing_listings=None):
        """Save listings to a JSON file, with option to update existing file"""
        if not listings and not existing_listings:
            print("No listings to save")
            return

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'kp_listings_{timestamp}.json'

        # Combine existing and new listings if provided
        final_listings = []
        if existing_listings:
            final_listings.extend(existing_listings)
        final_listings.extend(listings)

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(final_listings, f, ensure_ascii=False, indent=2)
            print(f"Successfully saved {len(final_listings)} listings to {filename}")
            return filename
        except Exception as e:
            print(f"Error saving to JSON: {e}")

    def scrape_directory(self, start_url, max_pages=5, update_existing=True):
        """Main scraping function"""
        print(f"Starting scrape of {start_url}")
        
        # Load existing listings if update_existing is True
        existing_listings = []
        if update_existing:
            # Find the most recent JSON file
            files = [f for f in os.listdir() if f.startswith('kp_listings_') and f.endswith('.json')]
            if files:
                latest_file = max(files)
                print(f"Loading existing listings from {latest_file}")
                existing_listings = self.load_existing_listings(latest_file)
                print(f"Loaded {len(existing_listings)} existing listings")

        all_listings = []
        current_url = start_url
        page_count = 0

        while current_url and (max_pages is None or page_count < max_pages):
            page_count += 1
            print(f"Scraping page {page_count}...")
            
            html = self.get_page_content(current_url)
            if not html:
                break

            listings = self.parse_listing(html)
            all_listings.extend(listings)
            print(f"Found {len(listings)} new listings on page {page_count}")

            current_url = self.get_next_page_url(html)
            if current_url:
                # Random delay between pages
                delay = random.uniform(2, 4)
                print(f"Waiting {delay:.1f} seconds before next page...")
                time.sleep(delay)
            else:
                print("No more pages to scrape")

        if all_listings:
            filename = self.save_to_json(all_listings, existing_listings if update_existing else None)
            print(f"Total listings scraped: {len(all_listings)} new, {len(existing_listings)} existing")
            print(f"Saved to {filename}")
        else:
            print("No new listings found")

if __name__ == "__main__":
    scraper = KupujemProdajemScraper()
    search_url = "https://kupujemprodajem.com/pretraga?keywords=kuca&locationId=62"
    scraper.scrape_directory(search_url, max_pages=5, update_existing=True)
