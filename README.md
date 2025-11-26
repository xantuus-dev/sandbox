# LinkedIn AI Business Scraper

A Python script to scrape LinkedIn for businesses interested in AI help, education, and automation.

## ⚠️ IMPORTANT DISCLAIMER

**This script is for EDUCATIONAL PURPOSES ONLY.**

LinkedIn's Terms of Service explicitly prohibit automated scraping. Using this script may result in:
- Account suspension or termination
- IP blocking
- Legal action
- Violation of computer fraud and abuse laws

### Recommended Alternatives

Instead of using this scraper, consider these legitimate options:

1. **LinkedIn API** (Official)
   - URL: https://developer.linkedin.com/
   - Requires application approval
   - Respects rate limits and ToS

2. **LinkedIn Sales Navigator**
   - Official LinkedIn tool for lead generation
   - Paid service with proper authorization

3. **Manual Research**
   - Use LinkedIn's built-in search features
   - Export data using official tools

4. **Third-Party Tools**
   - LinkedIn-approved data providers
   - Services with proper API access

## Use This Script Only If You Have

- [ ] Explicit written authorization from LinkedIn
- [ ] A legitimate business purpose
- [ ] Compliance with all applicable laws and ToS
- [ ] Proper data privacy and security measures
- [ ] Understanding of the legal risks involved

## Features

- Search for AI-related posts and businesses
- Multiple search keywords for comprehensive coverage
- Extract post content, author information, and engagement metrics
- Rate limiting to avoid detection
- Export results to multiple formats (CSV, Excel, JSON)
- Formatted table display of results
- Comprehensive logging

## Search Keywords

The script searches for posts containing:
- "looking for AI help"
- "need AI automation"
- "AI consulting needed"
- "machine learning services"
- "AI education needed"
- "artificial intelligence consulting"
- "business automation AI"
- "AI transformation help"

## Installation

### Prerequisites

- Python 3.8 or higher
- Google Chrome browser
- ChromeDriver (automatically managed by webdriver-manager)

### Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd sandbox
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**

   Create a `.env` file in the project root:
   ```bash
   LINKEDIN_EMAIL=your-email@example.com
   LINKEDIN_PASSWORD=your-password
   ```

   Or set environment variables directly:
   ```bash
   export LINKEDIN_EMAIL=your-email@example.com
   export LINKEDIN_PASSWORD=your-password
   ```

   **SECURITY NOTE:** Never commit your `.env` file to version control!

## Usage

### Basic Usage

Run the script:
```bash
python src/linkedin_scraper.py
```

### Advanced Usage

You can customize the scraper by modifying the script:

```python
from src.linkedin_scraper import LinkedInScraper

# Initialize scraper
scraper = LinkedInScraper()

# Set up browser (headless=True for background operation)
scraper.setup_driver(headless=False)

# Login
scraper.login()

# Scrape with custom parameters
scraper.scrape_all_keywords(max_results_per_keyword=20)

# Display results
scraper.display_results_table()

# Save in preferred format
scraper.save_to_csv('results.csv')
scraper.save_to_excel('results.xlsx')
scraper.save_to_json('results.json')

# Clean up
scraper.close()
```

### Customizing Search Keywords

Edit the `SEARCH_KEYWORDS` list in `src/linkedin_scraper.py`:

```python
SEARCH_KEYWORDS = [
    "your custom keyword 1",
    "your custom keyword 2",
    # Add more keywords...
]
```

## Output Formats

### CSV Output (`linkedin_ai_businesses.csv`)
Standard CSV file with all scraped data.

### Excel Output (`linkedin_ai_businesses.xlsx`)
Formatted Excel file with:
- Auto-adjusted column widths
- Headers
- Easy filtering and sorting

### JSON Output (`linkedin_ai_businesses.json`)
Structured JSON for programmatic access.

## Data Fields

Each scraped post includes:

| Field | Description |
|-------|-------------|
| `author` | Name of the post author or company |
| `title` | Author's title or company description |
| `content` | Post content (truncated to 200 characters) |
| `post_link` | Direct link to the LinkedIn post |
| `likes` | Number of likes/reactions |
| `comments` | Number of comments |
| `timestamp` | When the post was published |
| `search_keyword` | Which keyword found this post |
| `scraped_at` | When the data was scraped (ISO format) |

## Rate Limiting and Best Practices

The script includes several features to reduce detection risk:

1. **Rate Limiting:**
   - 2-second delay between scrolls
   - 5-second delay between keyword searches
   - Random user agent

2. **Browser Configuration:**
   - Disabled automation flags
   - Realistic scrolling behavior
   - Session management

3. **Logging:**
   - All activities logged to `linkedin_scraper.log`
   - Error tracking and debugging information

## Troubleshooting

### Login Issues

**Problem:** Login fails or account locked

**Solutions:**
- Use a dedicated scraping account (not your main account)
- Enable 2FA and use app-specific passwords
- Check if LinkedIn is blocking automation
- Consider using LinkedIn's official API

### Scraping Issues

**Problem:** No results or empty data

**Solutions:**
- LinkedIn may have changed their HTML structure
- Check if you're logged in successfully
- Inspect page elements and update selectors
- Reduce `max_results_per_keyword` to avoid rate limits

### ChromeDriver Issues

**Problem:** ChromeDriver not found or version mismatch

**Solutions:**
- Update to latest Chrome browser
- Reinstall selenium and webdriver-manager
- Manually download correct ChromeDriver version

## Legal and Ethical Considerations

### Before Using This Script

1. **Review LinkedIn's Terms of Service:**
   - Section 8.2 explicitly prohibits scraping
   - Violation may result in legal action

2. **Consider Data Privacy Laws:**
   - GDPR (Europe)
   - CCPA (California)
   - Other regional privacy regulations

3. **Respect Rate Limits:**
   - Don't overload LinkedIn's servers
   - Implement appropriate delays
   - Use during off-peak hours

4. **Business Ethics:**
   - Only collect publicly available data
   - Respect user privacy
   - Have a legitimate business purpose

### Safer Alternatives

1. **Use LinkedIn's Official Tools:**
   - LinkedIn Recruiter
   - Sales Navigator
   - Marketing Solutions

2. **Partner with Data Providers:**
   - Approved third-party vendors
   - Proper API access and licensing

3. **Manual Research:**
   - Time-consuming but compliant
   - Build genuine connections
   - Sustainable long-term strategy

## Project Structure

```
sandbox/
├── src/
│   └── linkedin_scraper.py    # Main scraper script
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── CLAUDE.md                   # AI assistant guidelines
├── .env                        # Environment variables (create this)
└── linkedin_scraper.log        # Log file (auto-generated)
```

## Contributing

If you have suggestions for improvements or find bugs:

1. Ensure changes comply with ethical guidelines
2. Test thoroughly before submitting
3. Document any new features
4. Follow existing code style

## License

This project is provided as-is for educational purposes only. The authors assume no responsibility for misuse or violations of LinkedIn's Terms of Service.

## Disclaimer

By using this script, you acknowledge that:

1. You understand the legal and ethical implications
2. You have proper authorization if required
3. You will use the script responsibly
4. You accept all risks associated with use
5. The authors are not liable for any consequences

## Support

For issues or questions:
- Check the troubleshooting section above
- Review LinkedIn's official API documentation
- Consider using legitimate alternatives

---

**Last Updated:** 2025-11-26

**Status:** Educational/Reference Implementation

**Recommended:** Use LinkedIn's official API for production use
