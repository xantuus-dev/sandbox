# Quick Start Guide

Get started with the LinkedIn AI Business Scraper in 5 minutes.

## ⚠️ Important Warning

**This tool is for EDUCATIONAL PURPOSES ONLY.** LinkedIn prohibits automated scraping. Use official APIs instead.

## Prerequisites

- Python 3.8+
- Google Chrome browser
- LinkedIn account (optional, but recommended)

## Installation

### Option 1: Automated Setup (Linux/Mac)

```bash
./setup.sh
```

### Option 2: Manual Setup

1. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up credentials:**
   ```bash
   cp .env.example .env
   nano .env  # Edit with your LinkedIn email and password
   ```

## Basic Usage

### Run the scraper:

```bash
# Activate virtual environment first
source venv/bin/activate

# Run the scraper
python src/linkedin_scraper.py
```

### Try examples:

```bash
python src/example_usage.py
```

## What You'll Get

The scraper will create three output files:

1. **linkedin_ai_businesses.csv** - Spreadsheet format
2. **linkedin_ai_businesses.xlsx** - Excel with formatting
3. **linkedin_ai_businesses.json** - JSON for programming

### Data Included:

- Company/person name
- Post content
- Direct link to post
- Engagement metrics (likes, comments)
- Timestamp
- Search keyword that found it

## Example Output

| Author | Title | Content | Post Link | Likes | Comments |
|--------|-------|---------|-----------|-------|----------|
| Tech Corp | AI Solutions | Looking for AI automation help... | [Link] | 25 | 5 |
| John Doe | CEO at StartupXYZ | Need machine learning consultant... | [Link] | 15 | 3 |

## Customization

### Change search keywords:

Edit `src/linkedin_scraper.py` and modify the `SEARCH_KEYWORDS` list:

```python
SEARCH_KEYWORDS = [
    "your keyword 1",
    "your keyword 2",
]
```

### Adjust results per keyword:

```python
scraper.scrape_all_keywords(max_results_per_keyword=20)  # Default is 10
```

### Run in headless mode (no browser window):

```python
scraper.setup_driver(headless=True)
```

## Troubleshooting

### Problem: Login fails

**Solution:**
- Check credentials in `.env` file
- Try manual login in browser first
- LinkedIn may require 2FA - use app-specific password

### Problem: No results found

**Solution:**
- Ensure you're logged in
- Try fewer results per keyword
- Check if LinkedIn has rate-limited you
- LinkedIn's HTML may have changed - update selectors

### Problem: ChromeDriver errors

**Solution:**
```bash
pip install --upgrade selenium webdriver-manager
```

## Need Help?

1. Read the full [README.md](README.md)
2. Check the [CLAUDE.md](CLAUDE.md) for development guidelines
3. Review example scripts in `src/example_usage.py`

## Legal Reminder

By using this tool, you acknowledge:
- You understand LinkedIn's ToS prohibits scraping
- You have proper authorization if required
- You accept all legal risks
- You will use this responsibly and ethically

**Recommended:** Use [LinkedIn's official API](https://developer.linkedin.com/) for production use.

---

**Questions?** Review the comprehensive documentation in README.md
