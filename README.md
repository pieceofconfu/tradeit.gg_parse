# tradeit.gg_parse

Python scripts for scraping **CS2 (CS:GO)** skin prices from **Tradeit.gg** using Selenium Chrome WebDriver, comparing them against **ByNoGame** Steam listings, and exporting arbitrage analysis spreadsheets to Excel.

---

## Repository Structure

| File | Responsibility |
| :--- | :--- |
| `cs2ex.py` | Opens `https://tradeit.gg/csgo/store` in Chrome via Selenium, pauses 15 seconds for manual scrolling to load dynamic listings, parses skin names from thumbnail URLs (`csgo/<name>_140x140.webp`) and TRY prices (`.price`), and exports `tradeit_prices.xlsx`. |
| `cs2.compare.py` | Scrapes Tradeit.gg store prices via Selenium (30-second manual scroll window), fetches up to 10 pages (`500` items/page) of ByNoGame listings from `https://gw.bynogame.com/steam-listings/v2/listings` via `cloudscraper`, matches items by skin name, calculates profit and profit ratio, and writes `kar_analizi.xlsx` sorted by profit descending. |

---

## Requirements

- **Python 3.8+**
- **Google Chrome** & matching **ChromeDriver** (auto-managed by Selenium 4+)
- Python packages:
  ```bash
  pip install selenium cloudscraper httpx pandas openpyxl
  ```

---

## Usage

### Export Tradeit.gg prices only
```bash
python cs2ex.py
```
Scroll through the opened Tradeit.gg Chrome window during the 15-second pause. Output is saved to `tradeit_prices.xlsx`.

### Compare Tradeit.gg vs. ByNoGame prices
```bash
python cs2.compare.py
```
Scroll through the opened Tradeit.gg Chrome window during the 30-second pause. The script then queries ByNoGame and exports matched rows (`Skin`, `ByNoGame Alış Fiyatı`, `Tradeit Satış Fiyatı`, `Kar`, `Kar Oranı (%)`) to `kar_analizi.xlsx`.
