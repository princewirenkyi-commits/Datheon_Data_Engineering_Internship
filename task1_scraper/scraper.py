import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START = "https://books.toscrape.com/"
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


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


html = load_page(START)
if html is None:
    print("Could not load the page. Check your internet connection.")
else:
    books = read_books(html, START)
    print("Books:", len(books))
    print(books[0])