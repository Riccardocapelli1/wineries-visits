# Jupyter Notebook Analysis

This directory contains a Jupyter Notebook for analyzing the wineries data.

## 🚀 How to Run

Ensure your virtual environment is set up and activated.

1. **Navigate to this directory:**
   ```bash
   cd jupyter
   ```

2. **Launch Jupyter Lab:**
   ```bash
   # From the project root (if using uv)
   uv run jupyter lab analysis.ipynb
   
   # OR if your venv is already active:
   jupyter lab analysis.ipynb
   ```

3. **Run the Notebook:**
   - Open `analysis.ipynb` in the Jupyter interface.
   - Click "Run" or "Run All Cells" to execute the analysis.

## 🔄 Data Workflow

1. **Connection**: The notebook connects to the `wineries.duckdb` database located in the parent directory (`../wineries.duckdb`).
2. **Extraction**: It executes a SQL query to select relevant fields (`name`, `review_average`, `review_count`, `place_type`, `website`, `address`) from the `wineries` table, ordered by review count.
3. **Visualization (Table)**: The raw data is loaded into a Pandas DataFrame and displayed as a table.
4. **Geocoding**: The script uses `geopy` (Nominatim) to convert the text addresses into Latitude/Longitude coordinates.
   - *Note*: To prevent hitting API rate limits during this demo, it processes a limited subset (top 10).
5. **Visualization (Map)**: A `folium` map is generated using the obtained coordinates to pin the wineries' locations.
