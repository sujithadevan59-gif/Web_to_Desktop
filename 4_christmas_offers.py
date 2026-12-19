"""Open the POWER Christmas campaign and identify visible offer snippets."""

import logging
import re
import time
from dataclasses import dataclass

import pyautogui
import pyperclip

from browser_automation import BrowserAutomation


CHRISTMAS_OFFERS_URL = "https://www.power.se/kampanj/erbjudanden/"
DEFAULT_LIMIT = 3

_PRICE = re.compile(
    r"(?:SEK\s*)?(?:[$€£]\s*)?\d[\d\s.,\u00a0]*(?:\s*(?:kr|SEK|[$€£]))",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ChristmasOfferSnippet:
    """A short, unmodified text excerpt surrounding a visible offer price."""

    visible_text: str
    offer_price: str


def extract_visible_offer_snippets(
    page_text: str,
    limit: int = DEFAULT_LIMIT,
) -> list[ChristmasOfferSnippet]:
    """Collect up to three adjacent title-and-price excerpts from copied text."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Result limit must be a positive integer.")

    lines = [line.strip() for line in page_text.splitlines() if line.strip()]
    snippets: list[ChristmasOfferSnippet] = []
    seen: set[str] = set()

    for index, line in enumerate(lines):
        price_match = _PRICE.search(line)
        if not price_match:
            continue

        title = line[: price_match.start()].strip(" -|:")
        if not title and index > 0 and not _PRICE.search(lines[index - 1]):
            title = lines[index - 1]

        if not title:
            continue

        visible_text = f"{title} | {price_match.group(0).strip()}"
        if visible_text in seen:
            continue

        seen.add(visible_text)
        snippets.append(
            ChristmasOfferSnippet(
                visible_text=visible_text,
                offer_price=price_match.group(0).strip(),
            )
        )
        if len(snippets) >= limit:
            break

    return snippets


def search_christmas_offers(
    browser: BrowserAutomation,
    limit: int = DEFAULT_LIMIT,
    wait_seconds: float = 8.0,
    logger: logging.Logger | None = None,
) -> list[ChristmasOfferSnippet]:
    """Open POWER's Christmas campaign and parse only copied visible text."""
    active_logger = logger or logging.getLogger(__name__)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Result limit must be a positive integer.")

    active_logger.info("Opening the POWER Christmas offers page.")
    browser.open_new_tab(CHRISTMAS_OFFERS_URL, wait_seconds=wait_seconds)
    pyautogui.hotkey("ctrl", "a")
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.5)

    try:
        page_text = pyperclip.paste()
    except pyperclip.PyperclipException:
        active_logger.exception("Could not read the copied Christmas offers page.")
        raise
    finally:
        pyautogui.press("esc")

    offers = extract_visible_offer_snippets(page_text, limit=limit)
    if not offers:
        active_logger.warning(
            "No visible offer snippets with prices were found on the campaign page."
        )
        return []

    active_logger.info("Found %d visible Christmas offer snippet(s).", len(offers))
    return offers
