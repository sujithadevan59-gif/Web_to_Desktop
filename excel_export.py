"""Create a formatted Excel workbook for researched Samsung TV listings."""

import logging
import re
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from christmas_offers import ChristmasOfferSnippet
from samsung_research import ProductListing


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIRECTORY = PROJECT_ROOT / "output"
OUTPUT_FILENAME = "Samsung_TV_Research.xlsx"
POWER_OFFERS_FILENAME = "POWER_Christmas_Offers.xlsx"
HEADERS = ("Product Name", "Brand", "Price", "Seller / Website", "Product URL")
POWER_OFFERS_HEADERS = ("Offer Details", "Offer Price")

_SWEDISH_PRICE = re.compile(
    r"^\s*(?P<amount>\d[\d\s\u00a0]*)(?:[,.](?P<decimal>\d{1,2}))?\s*(?P<currency>kr|SEK)\s*$",
    re.IGNORECASE,
)
_SYMBOL_PRICE = re.compile(
    r"^\s*(?P<symbol>[$€£])\s*(?P<amount>\d[\d,]*(?:\.\d{1,2})?)\s*$"
)


def _price_cell_value(price_text: str) -> tuple[float | str, str | None]:
    """Convert unambiguous prices to numbers and preserve other text as-is."""
    swedish_match = _SWEDISH_PRICE.fullmatch(price_text)
    if swedish_match:
        amount = re.sub(r"[\s\u00a0]", "", swedish_match.group("amount"))
        decimal = swedish_match.group("decimal")
        value = float(f"{amount}.{decimal}" if decimal else amount)
        currency = swedish_match.group("currency").upper()
        number_format = '#,##0.00 "kr"' if decimal else '#,##0 "kr"'
        if currency == "SEK":
            number_format = '#,##0.00 "SEK"' if decimal else '#,##0 "SEK"'
        return value, number_format

    symbol_match = _SYMBOL_PRICE.fullmatch(price_text)
    if symbol_match:
        amount = float(symbol_match.group("amount").replace(",", ""))
        symbol = symbol_match.group("symbol")
        return amount, f'"{symbol}"#,##0.00'

    return price_text, None


def _valid_product_url(url: str) -> bool:
    """Check that a URL can safely be attached as an Excel hyperlink."""
    parsed_url = urlsplit(url)
    return parsed_url.scheme in {"http", "https"} and bool(parsed_url.netloc)


def export_samsung_research(
    listings: Iterable[ProductListing],
    output_directory: Path | str | None = None,
    logger: logging.Logger | None = None,
) -> Path:
    """Write product listings to a styled workbook and verify the saved file."""
    active_logger = logger or logging.getLogger(__name__)
    directory = (
        Path(output_directory)
        if output_directory is not None
        else DEFAULT_OUTPUT_DIRECTORY
    )
    output_path = directory / OUTPUT_FILENAME
    directory.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Samsung TV Research"
    worksheet.merge_cells("A1:E1")
    title_cell = worksheet["A1"]
    title_cell.value = "Samsung QLED 4K 75 Inch TV Research"
    title_cell.font = Font(size=16, bold=True, color="FFFFFF")
    title_cell.fill = PatternFill("solid", fgColor="17365D")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    worksheet.row_dimensions[1].height = 28

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    header_font = Font(bold=True, color="17365D")
    thin_border = Border(
        left=Side(style="thin", color="B7C9D6"),
        right=Side(style="thin", color="B7C9D6"),
        top=Side(style="thin", color="B7C9D6"),
        bottom=Side(style="thin", color="B7C9D6"),
    )

    for column, header in enumerate(HEADERS, start=1):
        cell = worksheet.cell(row=3, column=column, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        cell.border = thin_border

    for row_number, listing in enumerate(listings, start=4):
        price_value, price_format = _price_cell_value(listing.price)
        values = (
            listing.product_name,
            listing.brand,
            price_value,
            listing.seller,
            listing.product_url,
        )
        for column, value in enumerate(values, start=1):
            cell = worksheet.cell(row=row_number, column=column, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = thin_border
            if column == 3 and price_format:
                cell.number_format = price_format
            if column == 5 and listing.product_url and _valid_product_url(listing.product_url):
                cell.hyperlink = listing.product_url
                cell.style = "Hyperlink"
                cell.border = thin_border

    column_widths = (48, 16, 18, 30, 60)
    for column, width in enumerate(column_widths, start=1):
        worksheet.column_dimensions[worksheet.cell(row=3, column=column).column_letter].width = width

    worksheet.freeze_panes = "A4"
    worksheet.auto_filter.ref = f"A3:E{max(3, worksheet.max_row)}"
    workbook.properties.title = "Samsung TV Product Research"
    workbook.properties.subject = "Visible Google Shopping listing details"

    try:
        workbook.save(output_path)
    except OSError:
        active_logger.exception("Could not save the Samsung research workbook.")
        raise

    if not output_path.is_file() or output_path.stat().st_size == 0:
        message = f"Workbook was not saved correctly: {output_path}"
        active_logger.error(message)
        raise OSError(message)

    active_logger.info("Saved Samsung research workbook to %s", output_path)
    return output_path


def export_christmas_offers(
    offers: Iterable[ChristmasOfferSnippet],
    output_directory: Path | str | None = None,
    logger: logging.Logger | None = None,
) -> Path:
    """Write detected POWER offers to a formatted Excel workbook."""
    active_logger = logger or logging.getLogger(__name__)
    directory = (
        Path(output_directory)
        if output_directory is not None
        else DEFAULT_OUTPUT_DIRECTORY
    )
    output_path = directory / POWER_OFFERS_FILENAME
    directory.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "POWER Christmas Offers"
    worksheet.merge_cells("A1:B1")
    title_cell = worksheet["A1"]
    title_cell.value = "POWER Christmas Offers"
    title_cell.font = Font(size=16, bold=True, color="FFFFFF")
    title_cell.fill = PatternFill("solid", fgColor="17365D")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    worksheet.row_dimensions[1].height = 28

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    header_font = Font(bold=True, color="17365D")
    thin_border = Border(
        left=Side(style="thin", color="B7C9D6"),
        right=Side(style="thin", color="B7C9D6"),
        top=Side(style="thin", color="B7C9D6"),
        bottom=Side(style="thin", color="B7C9D6"),
    )

    for column, header in enumerate(POWER_OFFERS_HEADERS, start=1):
        cell = worksheet.cell(row=3, column=column, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        cell.border = thin_border

    for row_number, offer in enumerate(offers, start=4):
        for column, value in enumerate(
            (offer.visible_text, offer.offer_price),
            start=1,
        ):
            cell = worksheet.cell(row=row_number, column=column, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = thin_border

    worksheet.column_dimensions["A"].width = 64
    worksheet.column_dimensions["B"].width = 20
    worksheet.freeze_panes = "A4"
    worksheet.auto_filter.ref = f"A3:B{max(3, worksheet.max_row)}"
    workbook.properties.title = "POWER Christmas Offers"
    workbook.properties.subject = "Visible offers from POWER's campaign page"

    try:
        workbook.save(output_path)
    except OSError:
        active_logger.exception("Could not save the POWER offers workbook.")
        raise

    if not output_path.is_file() or output_path.stat().st_size == 0:
        message = f"Workbook was not saved correctly: {output_path}"
        active_logger.error(message)
        raise OSError(message)

    active_logger.info("Saved POWER offers workbook to %s", output_path)
    return output_path
