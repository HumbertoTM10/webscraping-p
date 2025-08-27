import time
import random
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE = "https://books.toscrape.com/"

HEADERS = {
    "User-Agent": "WS-Codespaces/1.0 (+https://example.com)",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch(url: str) -> str:
    """GET a page and return decoded text (force UTF-8 to avoid 'Â£')."""
    print(f"Fetching: {url}")
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text


def parse_listing(html: str, current_url: str):
    """
    Parse one listing page.
    IMPORTANT: join all relative links (book links and 'next') against current_url,
    NOT against BASE, to preserve the '/catalogue/' path segment.
    """
    soup = BeautifulSoup(html, "html.parser")
    rows = []

    for art in soup.select("article.product_pod"):
        title = art.h3.a["title"]

        price_text = art.select_one(".price_color").get_text(strip=True)
        # keep only digits and dot to avoid '£', 'Â', commas, etc.
        price_num = re.sub(r"[^0-9.]", "", price_text)

        cls = art.p.get("class", [])
        rating = cls[1] if len(cls) > 1 else ""

        rel = art.h3.a["href"]
        link = urljoin(current_url, rel)  # << join against CURRENT page url

        rows.append(
            {"title": title, "price_gbp": float(price_num), "rating": rating, "url": link}
        )

    next_a = soup.select_one("li.next > a")
    next_url = urljoin(current_url, next_a["href"]) if next_a else None  # << CURRENT url
    if next_url:
        print(f"Next page: {next_url}")
    return rows, next_url


def main():
    url = urljoin(BASE, "catalogue/page-1.html")  # correct first page
    all_rows = []

    while url:
        html = fetch(url)
        rows, url = parse_listing(html, url)  # << PASS current url into parser
        all_rows.extend(rows)
        # be polite
        time.sleep(random.uniform(0.4, 1.0))

    df = pd.DataFrame(all_rows)
    df.to_csv("data/books_requests_bs4.csv", index=False)
    print(f"Saved {len(df)} rows -> data/books_requests_bs4.csv")


if __name__ == "__main__":
    main()
