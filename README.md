# E-Commerce Product Research & Automation System

A Windows Python GUI automation project for researching Samsung TV listings on
Google Shopping, exporting visible listing details to Excel, and capturing
screenshots of POWER's Christmas offers page.

The project uses PyAutoGUI for browser keyboard interaction and screenshots,
Pyperclip to copy visible page text, and OpenPyXL to create the workbook.

## Features

- Menu options for Samsung research, Christmas offer research, a complete run,
  and exit.
- Launches Google Chrome and navigates to the configured shopping pages.
- Copies visible browser text and keeps only matching Samsung QLED 4K 75-inch
  result lines.
- Exports Samsung details and detected POWER offers to formatted Excel
  workbooks.
- Captures timestamped screenshots of successive visible offer-page sections.
- Logs application activity and errors to a file and the console.
- Uses PyAutoGUI's failsafe; move the mouse pointer to a screen corner to stop
  PyAutoGUI actions.

## Requirements

- Windows
- Python 3.10 or newer
- Google Chrome

## Installation

Open this project folder in VS Code, then run these commands in the integrated
terminal:

```powershell
python -m pip install -r requirements.txt
python main.py
```

If `python` is not recognized in the terminal, select a Python 3.10+ interpreter
in VS Code and use that interpreter to install the requirements and run `main.py`.

## Menu

1. **Start Samsung TV Product Research** — searches for
   `Samsung QLED 4K 75 Inch TV` and writes the parsed visible results to Excel.
2. **Start Christmas Offer Research** — opens the POWER Christmas offers page,
   saves detected offer snippets to Excel, and captures up to three page views.
3. **Run Complete Automation** — launches Chrome once and attempts both
   workflows.
4. **Exit** — closes the menu.

## Output

The program creates output directories as needed:

```text
Ecommerce-Automation/
├── main.py
├── browser_automation.py
├── samsung_research.py
├── christmas_offers.py
├── excel_export.py
├── screenshot_manager.py
├── logger_config.py
├── requirements.txt
├── README.md
└── output/
    ├── Samsung_TV_Research.xlsx
    ├── POWER_Christmas_Offers.xlsx
    ├── Christmas_Offer_Screenshots/
    │   └── christmas_offer_view_<timestamp>_<number>.png
    └── Automation_Logs/
        └── automation.log
```

`Samsung_TV_Research.xlsx` includes a title, column headings, borders, adjusted
column widths, and numeric price formatting when the copied price is
unambiguous. Values that cannot be safely interpreted remain text. A URL is
hyperlinked only when its full HTTP(S) address is present in the copied text.
`POWER_Christmas_Offers.xlsx` contains each recognized offer excerpt and its
price. It is still created with headings if the page text contains no
recognized offers.

### Excel Output Preview

![Samsung TV research Excel output](screenshots/Samsung_TV_Research_Screenshot.png)

## Module Overview

- `main.py` — menu and workflow coordination.
- `browser_automation.py` — Chrome discovery/startup, navigation, waits, and
  new tabs.
- `samsung_research.py` — Google Shopping search and conservative parsing of
  copied visible text.
- `christmas_offers.py` — opens the POWER Christmas campaign and extracts
  snippets that contain visible prices.
- `excel_export.py` — creates and formats the Samsung and POWER workbooks.
- `screenshot_manager.py` — saves and verifies successive browser-view PNGs.
- `logger_config.py` — configures console and file logging.
- `requirements.txt` — third-party Python packages.

## Data and Browser Limitations

- Product information is not fabricated. If the copied page text does not
  clearly contain a matching title or price, that field is omitted or left
  blank. If no Samsung results are recognized, the workbook can contain only
  its headings.
- Google Shopping page layouts and copied text can change. If the title and
  price are not on the expected visible lines, the parser may return fewer than
  four results.
- Visible text copying usually does not include hidden product-link targets or
  seller links. Those fields remain blank unless their values are included in
  the copied text.
- Christmas screenshots are full-screen captures of successive page views,
  not cropped individual product cards. If scrolling does not change the
  screen, duplicate captures are skipped and fewer than three screenshots may
  be saved.
- Keep Chrome in the foreground on the relevant page while the automation is
  running. Website consent dialogs, layout changes, or automation blocks may
  prevent the expected text or screenshots from being captured.
- The modules have been syntax-checked and tested with mocked browser,
  clipboard, workbook, and screenshot operations. A live Chrome run and
  real-product data capture have not yet been verified.

## Safety

PyAutoGUI is configured with its failsafe enabled. If automation behaves
unexpectedly, move the mouse pointer to a screen corner to trigger the failsafe.


