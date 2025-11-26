#!/usr/bin/env python3
"""
LinkedIn AI Business Scraper

IMPORTANT DISCLAIMER:
This script is for EDUCATIONAL PURPOSES ONLY. LinkedIn's Terms of Service
prohibit automated scraping. Use of this script may result in account suspension.

RECOMMENDED ALTERNATIVES:
- LinkedIn API (official): https://developer.linkedin.com/
- LinkedIn Sales Navigator API
- Manual research with proper authorization

USE THIS SCRIPT ONLY IF YOU HAVE:
1. Explicit authorization from LinkedIn
2. A legitimate business purpose
3. Compliance with all applicable laws and ToS
"""

import os
import csv
import time
import json
from datetime import datetime
from typing import List, Dict, Optional
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('linkedin_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class LinkedInScraper:
    """
    LinkedIn scraper for finding businesses interested in AI help,
    education, and automation.
    """

    # Search keywords for AI-related content
    SEARCH_KEYWORDS = [
        "looking for AI help",
        "need AI automation",
        "AI consulting needed",
        "machine learning services",
        "AI education needed",
        "artificial intelligence consulting",
        "business automation AI",
        "AI transformation help"
    ]

    def __init__(self, email: Optional[str] = None, password: Optional[str] = None):
        """
        Initialize the scraper.

        Args:
            email: LinkedIn account email (use environment variable for security)
            password: LinkedIn account password (use environment variable for security)
        """
        self.email = email or os.getenv('LINKEDIN_EMAIL')
        self.password = password or os.getenv('LINKEDIN_PASSWORD')
        self.driver = None
        self.results = []

        if not self.email or not self.password:
            logger.warning("No credentials provided. Some features may be limited.")

    def setup_driver(self, headless: bool = False):
        """
        Set up Selenium WebDriver with Chrome.

        Args:
            headless: Run browser in headless mode
        """
        logger.info("Setting up Chrome WebDriver...")

        options = webdriver.ChromeOptions()

        if headless:
            options.add_argument('--headless')

        # Additional options for stability
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # Random user agent to appear more natural
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        self.driver = webdriver.Chrome(options=options)
        self.driver.implicitly_wait(10)

        logger.info("WebDriver setup complete")

    def login(self):
        """
        Log in to LinkedIn.
        """
        if not self.email or not self.password:
            raise ValueError("Email and password required for login")

        logger.info("Attempting to log in to LinkedIn...")

        try:
            self.driver.get('https://www.linkedin.com/login')
            time.sleep(2)

            # Enter email
            email_field = self.driver.find_element(By.ID, 'username')
            email_field.send_keys(self.email)

            # Enter password
            password_field = self.driver.find_element(By.ID, 'password')
            password_field.send_keys(self.password)

            # Click login button
            login_button = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
            login_button.click()

            # Wait for redirect
            time.sleep(5)

            # Check if login was successful
            if 'feed' in self.driver.current_url or 'feed' in self.driver.title.lower():
                logger.info("Successfully logged in to LinkedIn")
                return True
            else:
                logger.error("Login may have failed. Check credentials.")
                return False

        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            return False

    def search_posts(self, keyword: str, max_results: int = 20) -> List[Dict]:
        """
        Search for posts with specific keywords.

        Args:
            keyword: Search keyword
            max_results: Maximum number of results to collect

        Returns:
            List of post data dictionaries
        """
        logger.info(f"Searching for posts with keyword: '{keyword}'")

        posts = []

        try:
            # Navigate to search page
            search_url = f"https://www.linkedin.com/search/results/content/?keywords={keyword.replace(' ', '%20')}"
            self.driver.get(search_url)
            time.sleep(3)

            # Scroll to load more content
            scroll_attempts = 0
            max_scrolls = 5

            while scroll_attempts < max_scrolls and len(posts) < max_results:
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                scroll_attempts += 1

                # Parse current page
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')

                # Find post containers (LinkedIn's structure may change)
                post_containers = soup.find_all('div', {'class': 'feed-shared-update-v2'})

                for container in post_containers:
                    if len(posts) >= max_results:
                        break

                    try:
                        post_data = self._extract_post_data(container)
                        if post_data and post_data not in posts:
                            posts.append(post_data)
                            logger.info(f"Extracted post {len(posts)}/{max_results}")
                    except Exception as e:
                        logger.warning(f"Error extracting post data: {str(e)}")
                        continue

                # Rate limiting
                time.sleep(2)

            logger.info(f"Collected {len(posts)} posts for keyword '{keyword}'")

        except Exception as e:
            logger.error(f"Error searching posts: {str(e)}")

        return posts

    def _extract_post_data(self, container) -> Optional[Dict]:
        """
        Extract data from a post container.

        Args:
            container: BeautifulSoup element containing post data

        Returns:
            Dictionary with post data or None
        """
        try:
            # Extract author/company name
            author_elem = container.find('span', {'class': 'feed-shared-actor__name'})
            author = author_elem.get_text(strip=True) if author_elem else 'Unknown'

            # Extract author title/description
            title_elem = container.find('span', {'class': 'feed-shared-actor__description'})
            title = title_elem.get_text(strip=True) if title_elem else 'N/A'

            # Extract post content
            content_elem = container.find('div', {'class': 'feed-shared-text'})
            content = content_elem.get_text(strip=True) if content_elem else 'N/A'

            # Extract post link
            link_elem = container.find('a', {'class': 'app-aware-link'})
            post_link = 'https://www.linkedin.com' + link_elem['href'] if link_elem and 'href' in link_elem.attrs else 'N/A'

            # Extract engagement metrics
            likes_elem = container.find('span', {'class': 'social-details-social-counts__reactions-count'})
            likes = likes_elem.get_text(strip=True) if likes_elem else '0'

            comments_elem = container.find('button', {'class': 'social-details-social-counts__comments'})
            comments = comments_elem.get_text(strip=True) if comments_elem else '0'

            # Extract timestamp
            time_elem = container.find('span', {'class': 'feed-shared-actor__sub-description'})
            timestamp = time_elem.get_text(strip=True) if time_elem else 'Unknown'

            return {
                'author': author,
                'title': title,
                'content': content[:200] + '...' if len(content) > 200 else content,  # Truncate long content
                'post_link': post_link,
                'likes': likes,
                'comments': comments,
                'timestamp': timestamp,
                'scraped_at': datetime.now().isoformat()
            }

        except Exception as e:
            logger.warning(f"Error extracting post data: {str(e)}")
            return None

    def scrape_all_keywords(self, max_results_per_keyword: int = 10):
        """
        Scrape posts for all predefined keywords.

        Args:
            max_results_per_keyword: Maximum results per keyword
        """
        logger.info(f"Starting scrape for {len(self.SEARCH_KEYWORDS)} keywords")

        for i, keyword in enumerate(self.SEARCH_KEYWORDS, 1):
            logger.info(f"Processing keyword {i}/{len(self.SEARCH_KEYWORDS)}: '{keyword}'")

            posts = self.search_posts(keyword, max_results_per_keyword)

            for post in posts:
                post['search_keyword'] = keyword
                self.results.append(post)

            # Rate limiting between keywords
            time.sleep(5)

        logger.info(f"Scraping complete. Total results: {len(self.results)}")

    def save_to_csv(self, filename: str = 'linkedin_ai_businesses.csv'):
        """
        Save results to CSV file.

        Args:
            filename: Output CSV filename
        """
        if not self.results:
            logger.warning("No results to save")
            return

        logger.info(f"Saving {len(self.results)} results to {filename}")

        # Define CSV columns
        fieldnames = [
            'author',
            'title',
            'content',
            'post_link',
            'likes',
            'comments',
            'timestamp',
            'search_keyword',
            'scraped_at'
        ]

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.results)

        logger.info(f"Results saved to {filename}")

    def save_to_excel(self, filename: str = 'linkedin_ai_businesses.xlsx'):
        """
        Save results to Excel file with formatting.

        Args:
            filename: Output Excel filename
        """
        if not self.results:
            logger.warning("No results to save")
            return

        logger.info(f"Saving {len(self.results)} results to {filename}")

        df = pd.DataFrame(self.results)

        # Reorder columns for better readability
        column_order = [
            'author',
            'title',
            'content',
            'post_link',
            'likes',
            'comments',
            'timestamp',
            'search_keyword',
            'scraped_at'
        ]

        df = df[column_order]

        # Save to Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='AI Business Leads')

            # Auto-adjust column widths
            worksheet = writer.sheets['AI Business Leads']
            for i, col in enumerate(df.columns):
                max_length = max(
                    df[col].astype(str).apply(len).max(),
                    len(col)
                )
                worksheet.column_dimensions[chr(65 + i)].width = min(max_length + 2, 50)

        logger.info(f"Results saved to {filename}")

    def save_to_json(self, filename: str = 'linkedin_ai_businesses.json'):
        """
        Save results to JSON file.

        Args:
            filename: Output JSON filename
        """
        if not self.results:
            logger.warning("No results to save")
            return

        logger.info(f"Saving {len(self.results)} results to {filename}")

        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(self.results, jsonfile, indent=2, ensure_ascii=False)

        logger.info(f"Results saved to {filename}")

    def display_results_table(self):
        """
        Display results in a formatted table.
        """
        if not self.results:
            logger.warning("No results to display")
            return

        df = pd.DataFrame(self.results)

        # Select key columns for display
        display_columns = ['author', 'title', 'content', 'post_link', 'likes', 'search_keyword']
        df_display = df[display_columns]

        print("\n" + "="*100)
        print("LinkedIn AI Business Leads")
        print("="*100)
        print(df_display.to_string(index=False))
        print("="*100)
        print(f"\nTotal results: {len(self.results)}")

    def close(self):
        """
        Clean up and close the browser.
        """
        if self.driver:
            logger.info("Closing browser...")
            self.driver.quit()
            logger.info("Browser closed")


def main():
    """
    Main execution function.
    """
    print("\n" + "="*80)
    print("LinkedIn AI Business Scraper")
    print("="*80)
    print("\n⚠️  IMPORTANT DISCLAIMER:")
    print("This script is for EDUCATIONAL PURPOSES ONLY.")
    print("LinkedIn's Terms of Service prohibit automated scraping.")
    print("Use at your own risk. Account suspension may occur.")
    print("\nRecommended alternatives:")
    print("- LinkedIn API (official)")
    print("- LinkedIn Sales Navigator")
    print("- Manual research with authorization")
    print("="*80)

    # Ask for confirmation
    response = input("\nDo you have authorization to proceed? (yes/no): ")
    if response.lower() != 'yes':
        print("Exiting. Please use official LinkedIn APIs.")
        return

    # Initialize scraper
    scraper = LinkedInScraper()

    try:
        # Set up browser
        scraper.setup_driver(headless=False)

        # Login (requires credentials in environment variables)
        if scraper.email and scraper.password:
            if not scraper.login():
                print("Login failed. Check your credentials.")
                return
        else:
            print("\n⚠️  No credentials provided. Limited functionality.")
            print("Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables.")
            response = input("Continue anyway? (yes/no): ")
            if response.lower() != 'yes':
                return

        # Scrape data
        print("\nStarting scraping process...")
        scraper.scrape_all_keywords(max_results_per_keyword=10)

        # Display results
        scraper.display_results_table()

        # Save results
        print("\nSaving results...")
        scraper.save_to_csv()
        scraper.save_to_excel()
        scraper.save_to_json()

        print("\n✅ Scraping complete!")
        print("Results saved to:")
        print("  - linkedin_ai_businesses.csv")
        print("  - linkedin_ai_businesses.xlsx")
        print("  - linkedin_ai_businesses.json")

    except Exception as e:
        logger.error(f"Error during execution: {str(e)}")
        print(f"\n❌ Error: {str(e)}")

    finally:
        # Clean up
        scraper.close()


if __name__ == "__main__":
    main()
