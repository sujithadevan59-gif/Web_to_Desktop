"""Menu-driven entry point for the e-commerce research automation."""

import logging

import pyautogui
import pyperclip

from browser_automation import BrowserAutomation, BrowserAutomationError
from christmas_offers import search_christmas_offers
from excel_export import export_christmas_offers, export_samsung_research
from logger_config import configure_logging
from screenshot_manager import capture_christmas_offer_screenshots
from samsung_research import search_samsung_tvs


EXPECTED_AUTOMATION_ERRORS = (
    BrowserAutomationError,
    OSError,
    ValueError,
    pyperclip.PyperclipException,
    pyautogui.PyAutoGUIException,
)


def _create_browser(logger: logging.Logger) -> BrowserAutomation | None:
    """Create and launch Chrome, returning None when startup fails."""
    browser = BrowserAutomation(logger=logger)
    try:
        browser.launch_chrome()
    except (BrowserAutomationError, OSError) as error:
        logger.exception("Could not prepare Chrome for automation.")
        print(f"Chrome could not be started: {error}")
        return None
    return browser


def run_samsung_workflow(
    browser: BrowserAutomation,
    logger: logging.Logger,
) -> bool:
    """Research Samsung listings and save the Excel workbook."""
    try:
        listings = search_samsung_tvs(browser, logger=logger)
        if not listings:
            logger.warning("No Samsung listings were available to export.")
            print("No matching Samsung listings were found; an empty workbook will be saved.")

        workbook_path = export_samsung_research(listings, logger=logger)
    except EXPECTED_AUTOMATION_ERRORS as error:
        logger.exception("Samsung TV research did not finish successfully.")
        print(f"Samsung research failed: {error}")
        return False

    print(f"Samsung research workbook saved: {workbook_path}")
    return True


def run_christmas_workflow(
    browser: BrowserAutomation,
    logger: logging.Logger,
) -> bool:
    """Find visible Christmas offers and save screenshots of page sections."""
    try:
        offers = search_christmas_offers(browser, logger=logger)
        workbook_path = export_christmas_offers(offers, logger=logger)
        if offers:
            print("Visible Christmas offer snippets:")
            for offer in offers:
                print(f"- {offer.visible_text}")
        else:
            logger.warning("No offer snippets were available from the page text.")
            print("No offer snippets were recognized; an empty workbook was saved.")
        print(f"POWER offer workbook saved: {workbook_path}")

        screenshot_paths = capture_christmas_offer_screenshots(
            count=3,
            logger=logger,
        )
    except EXPECTED_AUTOMATION_ERRORS as error:
        logger.exception("Christmas offer research did not finish successfully.")
        print(f"Christmas offer research failed: {error}")
        return False

    if not screenshot_paths:
        logger.warning("No Christmas screenshots were saved.")
        print("No distinct screenshots were saved.")
        return False

    for screenshot_path in screenshot_paths:
        print(f"Screenshot saved: {screenshot_path}")
    return True


def run_complete_automation(logger: logging.Logger) -> None:
    """Launch Chrome once and attempt both research workflows."""
    browser = _create_browser(logger)
    if browser is None:
        return

    run_samsung_workflow(browser, logger)
    run_christmas_workflow(browser, logger)


def main() -> None:
    """Show the menu and run the selected automation workflow."""
    logger = configure_logging()

    while True:
        print("\nE-Commerce Product Research & Automation System")
        print("1. Start Samsung TV Product Research")
        print("2. Start Christmas Offer Research")
        print("3. Run Complete Automation")
        print("4. Exit")
        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            browser = _create_browser(logger)
            if browser is not None:
                run_samsung_workflow(browser, logger)
        elif choice == "2":
            browser = _create_browser(logger)
            if browser is not None:
                run_christmas_workflow(browser, logger)
        elif choice == "3":
            run_complete_automation(logger)
        elif choice == "4":
            logger.info("User exited the application.")
            print("Exiting.")
            break
        else:
            print("Invalid choice. Enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
