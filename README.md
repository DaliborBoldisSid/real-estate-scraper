# Real Estate Listing Scraper

Web scraper for extracting property listings from kupujemprodajem.com (Serbian marketplace).

## Overview

Production-ready web scraper for collecting real estate data from kupujemprodajem.com. Features robust error handling, deduplication, and structured data extraction.

## Features

- Property listing extraction (price, location, details)
- Session management with custom headers
- Retry logic for failed requests (3 attempts)
- Duplicate URL tracking and prevention
- Metadata extraction (views, favorites, timestamps)
- JSON output with structured data
- Progress reporting

## Tech Stack

- **requests** - HTTP client with session management
- **beautifulsoup4** - HTML parsing and content extraction
- **json** - Data serialization

## Data Extracted

- Property title
- Price
- Location
- Number of views
- Number of favorites
- Posting timestamp
- Property details/description
- Images (URLs)
- Listing URL

## Usage

```bash
python scraper.py
```

## Output Format

```json
[
  {
    "url": "https://www.kupujemprodajem.com/...",
    "title": "Stan u centru - 60m2",
    "price": "75000 EUR",
    "location": "Beograd",
    "views": 1234,
    "favorites": 56,
    "posted": "2025-01-15",
    "details": "Property description...",
    "images": ["url1", "url2"]
  }
]
```

## Use Cases

- Real estate market analysis
- Price monitoring and trends
- Property aggregation
- Investment research

## Implementation Features

- **Session persistence** - Reuses HTTP connections
- **Custom user-agent** - Avoids basic bot detection
- **Deduplication** - Tracks seen URLs to prevent duplicates
- **Error handling** - Graceful failure with retries
- **Rate limiting** - Respectful scraping intervals

## Configuration

- Search parameters: Location, price range, property type
- Output file: Configurable path
- Retry attempts: Configurable (default 3)
- Request timeout: Configurable (default 30s)

## Legal Note

Respect the website's terms of service and robots.txt. Use for personal research and analysis only.
