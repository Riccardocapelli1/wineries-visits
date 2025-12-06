# Google-Maps-Scraper (uv version)

This Python script utilizes the Playwright library to perform web scraping and data extraction from Google Maps, efficiently managed by `uv`.

## Prerequisites
- `uv` installed (see [astral.sh/uv](https://astral.sh/uv))
- Python 3.8+

## Installation

1. Clone this repository (if not already done).
2. Navigate to this folder:
   ```bash
   cd uv-migration
   ```
3. Sync dependencies using `uv`:
   ```bash
   uv sync
   ```
4. Install Playwright browsers:
   ```bash
   uv run playwright install
   ```

## Usage

Run the script using `uv run`:

```bash
uv run main.py -s "Turkish Restaurants in Toronto Canada" -t 20
```

### Options
- `-s` or `--search`: Search query (default: "turkish stores in toronto Canada")
- `-t` or `--total`: Number of results to scrape (default: 1)
- `-o` or `--output`: Output CSV file path (default: result.csv)
- `--append`: Append results to the output file instead of overwriting

## Example

```bash
uv run main.py -s "azienda vinicola vicino a bolzano, Italia" -t 100 -o bolzano_wineries.csv
```

## Notes
- This version uses `uv` for faster dependency resolution and management.
- The script runs in a visible browser window.
