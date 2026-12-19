"""Capture and verify screenshots of visible Christmas offer page sections."""

import hashlib
import logging
import math
import time
from datetime import datetime
from pathlib import Path

import pyautogui


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_SCREENSHOT_DIRECTORY = (
    PROJECT_ROOT / "output" / "Christmas_Offer_Screenshots"
)


def capture_christmas_offer_screenshots(
    count: int = 3,
    output_directory: Path | str | None = None,
    wait_seconds: float = 1.0,
    logger: logging.Logger | None = None,
) -> list[Path]:
    """Save separate screenshots of successive visible offer-page sections."""
    active_logger = logger or logging.getLogger(__name__)
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("Screenshot count must be a positive integer.")
    if isinstance(wait_seconds, bool) or not isinstance(wait_seconds, (int, float)):
        raise TypeError("Wait time must be a number.")
    if not math.isfinite(wait_seconds) or wait_seconds < 0:
        raise ValueError("Wait time must be finite and non-negative.")

    directory = (
        Path(output_directory)
        if output_directory is not None
        else DEFAULT_SCREENSHOT_DIRECTORY
    )
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError:
        active_logger.exception("Could not create the screenshot directory.")
        raise

    run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saved_paths: list[Path] = []
    previous_image_hash: bytes | None = None

    try:
        pyautogui.press("home")
        time.sleep(wait_seconds)

        for index in range(1, count + 1):
            image = pyautogui.screenshot()
            image_hash = hashlib.sha256(image.tobytes()).digest()
            if image_hash == previous_image_hash:
                active_logger.warning(
                    "The visible page did not change after scrolling; stopping screenshot capture."
                )
                break

            screenshot_path = directory / (
                f"christmas_offer_view_{run_timestamp}_{index:02d}.png"
            )
            image.save(screenshot_path)
            if not screenshot_path.is_file() or screenshot_path.stat().st_size == 0:
                raise OSError(f"Screenshot was not saved correctly: {screenshot_path}")

            saved_paths.append(screenshot_path)
            previous_image_hash = image_hash
            active_logger.info("Saved screenshot to %s", screenshot_path)

            if index < count:
                pyautogui.press("pagedown")
                time.sleep(wait_seconds)
    except (OSError, pyautogui.PyAutoGUIException):
        active_logger.exception("Could not capture or save the offer screenshots.")
        raise

    return saved_paths
