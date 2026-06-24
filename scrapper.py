from firecrawl import Firecrawl
from pydantic import BaseModel
import pandas as pd
import re
import time

app = Firecrawl(
    api_key="FIRECRAWL_API_KEY"
)

# ---------------------------------
# Step 1: Discover listing URLs
# ---------------------------------

print("Discovering property listings...")

map_result = app.map_url(
    "https://sa.aqar.fm",
    limit=5000
)

# Extract URLs from LinkResult objects
all_urls = [link.url for link in map_result.links]

# Property listings appear to end with a 7-digit property ID
listing_urls = [
    url
    for url in all_urls
    if re.search(r"-\d{7}$", url)
]

listing_urls = list(set(listing_urls))

print(f"Found {len(listing_urls)} listing URLs")

# ---------------------------------
# Step 2: Define extraction schema
# ---------------------------------

class PropertyInfo(BaseModel):
    property_img: str | None = None
    property_title: str | None = None
    property_description: str | None = None

    # Keep as text and normalize later
    price_text: str | None = None

    area: float | None = None
    features: str | None = None

# ---------------------------------
# Step 3: Price Normalizer
# ---------------------------------

def normalize_price(price_text):

    if not price_text:
        return None

    text = str(price_text).strip()

    try:

        # Example: 950000
        numeric_match = re.search(
            r"(\d[\d,]*)",
            text
        )

        if numeric_match:
            value = numeric_match.group(1).replace(",", "")
            return float(value)

        # Example: 1.2 مليون
        if "مليون" in text:

            num_match = re.search(
                r"(\d+(\.\d+)?)",
                text
            )

            if num_match:
                return float(num_match.group(1)) * 1_000_000

        # Example: 950 ألف
        if "ألف" in text:

            num_match = re.search(
                r"(\d+(\.\d+)?)",
                text
            )

            if num_match:
                return float(num_match.group(1)) * 1_000

    except Exception:
        pass

    return None

# ---------------------------------
# Step 4: Scrape Listings
# ---------------------------------

properties = []

for idx, url in enumerate(listing_urls):

    try:

        print(
            f"[{idx + 1}/{len(listing_urls)}] Scraping {url}"
        )

        result = app.scrape(
            url,
            formats=[
                {
                    "type": "json",
                    "schema": PropertyInfo.model_json_schema()
                }
            ],
            only_main_content=False,
            timeout=120000
        )

        # Firecrawl v2 response handling
        data = result.json

        if not data:
            continue

        property_id_match = re.search(
            r"(\d{7})$",
            url
        )

        property_id = (
            property_id_match.group(1)
            if property_id_match
            else None
        )

        data["property_id"] = property_id
        data["url"] = url

        price = normalize_price(
            data.get("price_text")
        )

        data["price_sar"] = price

        # Filter > 100k SAR
        if price and price > 100000:
            properties.append(data)

        time.sleep(1)

    except Exception as e:

        print(
            f"Failed for {url}"
        )
        print(e)

# ---------------------------------
# Step 5: Export Results
# ---------------------------------

df = pd.DataFrame(properties)

output_file = "outputs/aqar_properties_over_100k.csv"

df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("=" * 50)
print(f"Saved {len(df)} properties")
print(f"Output file: {output_file}")
print("=" * 50)