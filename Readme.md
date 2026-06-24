# Aqar Property Scraper using Firecrawl

## Overview

This project extracts property listings from Aqar using Firecrawl.

### Approach

1. Discover website URLs using Firecrawl Map
2. Identify listing pages using URL pattern analysis
3. Extract structured property data using JSON schema
4. Normalize price information
5. Filter properties above 100,000 SAR
6. Export results to CSV

## Tech Stack

- Python
- Firecrawl
- Pandas
- Pydantic

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```bash
FIRECRAWL_API_KEY=your_api_key
```

Run:

```bash
python scraper.py
```