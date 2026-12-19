"""Search Google Shopping and extract visible Samsung TV listing details."""

import logging
import re
import time
from dataclasses import dataclass
from urllib.parse import quote_plus, urlsplit

import pyautogui
import pyperclip

from browser_automation import BrowserAutomation


DEFAULT_QUERY = "Samsung QLED 4K 75 Inch TV"
GOOGLE_SHOPPING_URL = "https://www.google.com/search?tbm=shop&q={query}"

_PRODUCT_LINE = re.compile(
    r"\bsamsung\b.*\bqled\b.*\b75\b.*\b4k\b|\bsamsung\b.*\b75\b.*\bqled\b.*\b4k\b",
    re.IGNORECASE,
)
_PRICE = re.compile(
    r"(?:SEK\s*)?(?:[$€£]\s*)?\d[\d\s.,\u00a0]*(?:\s*(?:kr|SEK|[$€£]))",
    re.IGNORECASE,
)
_URL = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)


@dataclass(frozen=True)
class ProductListing:
    """Details copied from one visible shopping result."""

    product_name: str
    brand: str
    price: str = ""
    seller: str = ""
    product_url: str = ""


def build_search_url(query: str = DEFAULT_QUERY) -> str:
    """Build a Google Shopping URL with the supplied search terms."""
    if not query.strip():
        raise ValueError("Search query cannot be empty.")
    return GOOGLE_SHOPPING_URL.format(query=quote_plus(query.strip()))


def _is_matching_product_line(line: str) -> bool:
    """Check that a line visibly names a Samsung 75-inch QLED 4K product."""
    return _PRODUCT_LINE.search(line) is not None


def _seller_from_url(url: str) -> str:
    """Use a visible product URL's host as the seller when available."""
    if not url:
        return ""
    return urlsplit(url).netloc.removeprefix("www.")


def parse_visible_listings(page_text: str, limit: int = 4) -> list[ProductListing]:
    """Extract only clearly matching product titles and nearby visible details."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Result limit must be a positive integer.")

    lines = [line.strip() for line in page_text.splitlines() if line.strip()]
    matching_indexes = [
        index for index, line in enumerate(lines) if _is_matching_product_line(line)
    ]
    listings: list[ProductListing] = []

    for position, line_index in enumerate(matching_indexes[:limit]):
        next_product_index = (
            matching_indexes[position + 1]
            if position + 1 < len(matching_indexes)
            else min(line_index + 8, len(lines))
        )
        block = lines[line_index:next_product_index]
        product_url = next(
            (match.group(0).rstrip(".,)") for item in block if (match := _URL.search(item))),
            "",
        )
        price = next(
            (match.group(0).strip() for item in block if (match := _PRICE.search(item))),
            "",
        )
        listings.append(
            ProductListing(
                product_name=lines[line_index],
                brand="Samsung",
                price=price,
                seller=_seller_from_url(product_url),
                product_url=product_url,
            )
        )

    return listings


def search_samsung_tvs(
    browser: BrowserAutomation,
    query: str = DEFAULT_QUERY,
    limit: int = 4,
    wait_seconds: float = 8.0,
    logger: logging.Logger | None = None,
) -> list[ProductListing]:
    """Open Google Shopping, copy its visible text, and parse matching listings."""
    pyautogui.FAILSAFE = True
    active_logger = logger or logging.getLogger(__name__)
    search_url = build_search_url(query)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Result limit must be a positive integer.")

    active_logger.info("Searching Google Shopping for: %s", query)
    browser.open_new_tab(search_url, wait_seconds=wait_seconds)
    pyautogui.hotkey("ctrl", "a")
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.5)

    try:
        page_text = pyperclip.paste()
    except pyperclip.PyperclipException:
        active_logger.exception("Could not read the copied shopping results.")
        raise
    finally:
        pyautogui.press("esc")

    listings = parse_visible_listings(page_text, limit=limit)
    if not listings:
        active_logger.warning(
            "No matching Samsung TV listings were found in the copied page text."
        )
        return []

    active_logger.info("Found %d matching listing(s).", len(listings))
    return listings
