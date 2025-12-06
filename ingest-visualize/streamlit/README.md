# Streamlit Wineries Explore

This directory contains a Streamlit web application for interactively exploring the wineries data.

## 🚀 How to Run

Ensure your virtual environment is set up and activated.

1. **Navigate to this directory:**
   ```bash
   cd streamlit
   ```

2. **Run the App:**
   ```bash
   # From the project root (if using uv)
   uv run streamlit run app.py
   
   # OR if your venv is already active:
   streamlit run app.py
   ```

3. **Access the App:**
   - The app will likely open automatically in your browser.
   - If not, visit the URL provided in the terminal (usually `http://localhost:8501`).

## 🔄 Data Workflow

1. **Connection**: The app connects to the `wineries.duckdb` database located in the parent directory (`../wineries.duckdb`).
2. **Extraction**: It fetches data from the `wineries` table (`name`, `review_average`, `review_count`, `place_type`, `website`, `address`).
3. **Caching**: Data loading is cached (`@st.cache_data`) to improve performance on subsequent reloads.
4. **Visualization (Table)**: Displays the dataset in an interactive dataframe.
5. **Interactive Geocoding**:
   - A checkbox "Show Map" triggers the geocoding process.
   - Addresses are geocoded using `geopy`.
   - Results are displayed on an interactive Leaflet map using `folium` and `streamlit-folium`.
