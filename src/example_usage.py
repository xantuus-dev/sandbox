#!/usr/bin/env python3
"""
Example usage of the LinkedIn AI Business Scraper

This script demonstrates how to use the LinkedInScraper class
with custom configurations.
"""

import os
from linkedin_scraper import LinkedInScraper


def example_basic_usage():
    """
    Basic usage example - scrape with default settings.
    """
    print("=== Basic Usage Example ===\n")

    # Initialize scraper (credentials from environment variables)
    scraper = LinkedInScraper()

    try:
        # Set up browser
        scraper.setup_driver(headless=False)

        # Login
        if scraper.email and scraper.password:
            scraper.login()

        # Scrape data (10 results per keyword)
        scraper.scrape_all_keywords(max_results_per_keyword=10)

        # Display results
        scraper.display_results_table()

        # Save to all formats
        scraper.save_to_csv('basic_results.csv')
        scraper.save_to_excel('basic_results.xlsx')
        scraper.save_to_json('basic_results.json')

    finally:
        scraper.close()


def example_custom_keywords():
    """
    Example with custom search keywords.
    """
    print("=== Custom Keywords Example ===\n")

    # Initialize scraper
    scraper = LinkedInScraper()

    # Override default keywords with custom ones
    scraper.SEARCH_KEYWORDS = [
        "hiring AI engineer",
        "seeking machine learning expert",
        "need data scientist"
    ]

    try:
        scraper.setup_driver(headless=False)

        if scraper.email and scraper.password:
            scraper.login()

        # Scrape with custom keywords
        scraper.scrape_all_keywords(max_results_per_keyword=15)

        # Save results
        scraper.save_to_excel('custom_keywords_results.xlsx')

    finally:
        scraper.close()


def example_single_keyword():
    """
    Example: Search for a single keyword.
    """
    print("=== Single Keyword Example ===\n")

    scraper = LinkedInScraper()

    try:
        scraper.setup_driver(headless=False)

        if scraper.email and scraper.password:
            scraper.login()

        # Search for a single keyword
        keyword = "AI automation consultant"
        posts = scraper.search_posts(keyword, max_results=20)

        # Add keyword to results
        for post in posts:
            post['search_keyword'] = keyword
            scraper.results.append(post)

        # Display and save
        scraper.display_results_table()
        scraper.save_to_csv(f'single_keyword_{keyword.replace(" ", "_")}.csv')

    finally:
        scraper.close()


def example_headless_mode():
    """
    Example: Run in headless mode (no browser window).
    """
    print("=== Headless Mode Example ===\n")

    scraper = LinkedInScraper()

    try:
        # Run without showing browser window
        scraper.setup_driver(headless=True)

        if scraper.email and scraper.password:
            scraper.login()

        scraper.scrape_all_keywords(max_results_per_keyword=5)

        # Save results
        scraper.save_to_json('headless_results.json')

        print(f"Scraped {len(scraper.results)} posts in headless mode")

    finally:
        scraper.close()


def example_data_analysis():
    """
    Example: Analyze scraped data with pandas.
    """
    print("=== Data Analysis Example ===\n")

    import pandas as pd

    scraper = LinkedInScraper()

    try:
        scraper.setup_driver(headless=False)

        if scraper.email and scraper.password:
            scraper.login()

        scraper.scrape_all_keywords(max_results_per_keyword=10)

        # Convert to DataFrame
        df = pd.DataFrame(scraper.results)

        # Analyze results
        print("\n--- Analysis ---")
        print(f"Total posts: {len(df)}")
        print(f"\nPosts per keyword:")
        print(df['search_keyword'].value_counts())
        print(f"\nTop authors:")
        print(df['author'].value_counts().head(10))

        # Filter high-engagement posts
        df['likes_numeric'] = pd.to_numeric(df['likes'].str.replace(',', ''), errors='coerce')
        high_engagement = df[df['likes_numeric'] > 10]

        print(f"\nHigh-engagement posts (>10 likes): {len(high_engagement)}")

        # Save filtered results
        high_engagement.to_excel('high_engagement_leads.xlsx', index=False)

    finally:
        scraper.close()


def main():
    """
    Main function to run examples.
    """
    print("\nLinkedIn AI Business Scraper - Usage Examples\n")
    print("Choose an example to run:")
    print("1. Basic usage (default settings)")
    print("2. Custom keywords")
    print("3. Single keyword search")
    print("4. Headless mode")
    print("5. Data analysis")
    print("0. Exit")

    choice = input("\nEnter your choice (0-5): ")

    examples = {
        '1': example_basic_usage,
        '2': example_custom_keywords,
        '3': example_single_keyword,
        '4': example_headless_mode,
        '5': example_data_analysis
    }

    if choice in examples:
        try:
            examples[choice]()
            print("\n✅ Example completed successfully!")
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
    elif choice == '0':
        print("Exiting...")
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
