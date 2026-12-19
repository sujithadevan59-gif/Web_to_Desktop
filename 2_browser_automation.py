"""PyAutoGUI helpers for launching and controlling Google Chrome."""

import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

import pyautogui
import pyperclip


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1


class BrowserAutomationError(RuntimeError):
    """Raised when a browser action cannot be completed."""


class BrowserAutomation:
    """Launch Chrome and navigate with keyboard automation."""

    def __init__(
        self,
        logger: logging.Logger | None = None,
        default_wait: float = 2.0,
    ) -> None:
        """Store the logger and default page-loading delay."""
        self.logger = logger or logging.getLogger(__name__)
        self.default_wait = self._validate_wait(default_wait)
        self._process: subprocess.Popen | None = None

    @staticmethod
    def _validate_wait(seconds: float) -> float:
        """Reject invalid delays before passing them to time.sleep."""
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
            raise TypeError("Wait time must be a number.")
        if seconds < 0 or seconds == float("inf") or seconds != seconds:
            raise ValueError("Wait time must be a finite, non-negative number.")
        return float(seconds)

    @staticmethod
    def _find_chrome() -> Path | None:
        """Find Chrome using PATH and common Windows installation folders."""
        chrome_on_path = shutil.which("chrome") or shutil.which("chrome.exe")
        if chrome_on_path:
            return Path(chrome_on_path)

        install_directories = [
            os.environ.get("PROGRAMFILES"),
            os.environ.get("PROGRAMFILES(X86)"),
            os.environ.get("LOCALAPPDATA"),
        ]
        for directory in install_directories:
            if directory:
                candidate = Path(directory) / "Google" / "Chrome" / "Application" / "chrome.exe"
                if candidate.is_file():
                    return candidate
        return None

    def launch_chrome(self, startup_wait: float = 3.0) -> None:
        """Start Chrome and wait briefly for its window to become available."""
        delay = self._validate_wait(startup_wait)
        chrome_path = self._find_chrome()
        if chrome_path is None:
            message = "Google Chrome was not found. Install Chrome or add it to PATH."
            self.logger.error(message)
            raise BrowserAutomationError(message)

        try:
            self._process = subprocess.Popen([str(chrome_path), "about:blank"])
        except OSError as error:
            self.logger.exception("Could not start Google Chrome.")
            raise BrowserAutomationError("Could not start Google Chrome.") from error

        self.logger.info("Started Google Chrome.")
        self.wait(delay)

    def navigate_to(self, url: str, wait_seconds: float | None = None) -> None:
        """Open a validated HTTP(S) URL using Chrome's address bar."""
        parsed_url = urlsplit(url)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise ValueError("URL must be an absolute HTTP or HTTPS address.")

        delay = self.default_wait if wait_seconds is None else self._validate_wait(wait_seconds)
        try:
            pyperclip.copy(url)
            pyautogui.hotkey("ctrl", "l")
            pyautogui.hotkey("ctrl", "v")
            pyautogui.press("enter")
        except pyperclip.PyperclipException as error:
            self.logger.exception("Could not copy the URL to the clipboard.")
            raise BrowserAutomationError("Could not copy the URL to the clipboard.") from error

        self.logger.info("Navigating to %s", url)
        self.wait(delay)

    def open_new_tab(
        self,
        url: str | None = None,
        wait_seconds: float | None = None,
    ) -> None:
        """Open a new tab, optionally navigating it to a URL."""
        pyautogui.hotkey("ctrl", "t")
        if url is not None:
            self.navigate_to(url, wait_seconds)
            return

        delay = self.default_wait if wait_seconds is None else self._validate_wait(wait_seconds)
        self.wait(delay)

    def wait(self, seconds: float) -> None:
        """Pause for a validated number of seconds and log the delay."""
        delay = self._validate_wait(seconds)
        self.logger.debug("Waiting %.2f seconds for the browser.", delay)
        time.sleep(delay)
