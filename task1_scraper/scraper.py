import csv
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START = "https://books.toscrape.com/"
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
TARGET = 100
OUTPUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "books.csv"


def load_page(address):
    """Return the page's HTML, or None after 3 failed attempts."""
    for attempt in range(1, 4):
        try:
            response = requests.get(address, timeout=10)
            response.raise_for_status()
            response.encoding = "utf-8"
            return response.text
        except requests.RequestException:
            print(f"Attempt {attempt} of 3 failed: {address}")
            time.sleep(1)
    return None


def read_books(html, address):
    """Return a list of dictionaries, one for each book on the page."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for box in soup.select("article.product_pod"):
        link = box.h3.a
        price = box.select_one(".price_color").text
        books.append({
            "title": link["title"],
            "price": float(price.split("\u00a3")[-1]),
            "rating": RATING[box.select_one(".star-rating")["class"][1]],
            "stock": box.select_one(".availability").text.strip(),
            "url": urljoin(address, link["href"]),
        })
    return books


def find_next(html, address):
    """Return the address of the next page, or None on the last page."""
    link = BeautifulSoup(html, "html.parser").select_one("li.next a")
    return urljoin(address, link["href"]) if link else None


def save_books(books):
    """Write the books to the CSV file."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["title", "price", "rating", "stock", "url"])
        writer.writeheader()
        writer.writerows(books)


def main():
    address = START
    books = []
    seen = set()
    page = 1
    repeated = 0
    failed = 0

    while address and len(books) < TARGET:
        html = load_page(address)
        if html is None:
            failed += 1
            break

        found = read_books(html, address)
        print(f"Page {page}   {len(found)} books")
        if len(found) != 20:
            print("Warning: expected 20 books on this page")

        for book in found:
            if book["url"] in seen:
                repeated += 1
            else:
                seen.add(book["url"])
                books.append(book)

        address = find_next(html, address)
        page += 1
        time.sleep(1)

    if len(books) >= TARGET:
        save_books(books)
        print(f"\nSaved {len(books)} books to data/raw/books.csv")
    else:
        print(f"\nOnly {len(books)} books found, so nothing was saved. Check your internet.")
    print(f"Repeated: {repeated}    Failed pages: {failed}")


if __name__ == "__main__":
    main()