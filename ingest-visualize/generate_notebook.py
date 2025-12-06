import nbformat as nbf
import os

nb = nbf.v4.new_notebook()

text_cell = nbf.v4.new_markdown_cell("""
# Wineries Analysis
This notebook analyzes wineries data from DuckDB.
""")

import_cell = nbf.v4.new_code_cell("""
import duckdb
import pandas as pd
import folium
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
import os
""")

load_data_cell = nbf.v4.new_code_cell("""
# Connect to DuckDB
db_path = '../wineries.duckdb'
con = duckdb.connect(db_path)

# Query data
query = \"\"\"
SELECT 
    name, 
    reviews_average as review_average, 
    reviews_count as review_count, 
    place_type, 
    website,
    address
FROM wineries
ORDER BY reviews_count DESC
\"\"\"
df = con.execute(query).df()
con.close()

# Display table
df.head(100)
""")

geocode_cell = nbf.v4.new_code_cell("""
# Geocoding
geolocator = Nominatim(user_agent="winery_explorer")
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)

# To avoid re-geocoding everything every time, in a real app we'd cache this.
# For this demo, we'll try to geocode the top 100 to avoid timeouts/limits in demo
df_map = df.head(100).copy()

print("Geocoding addresses...")
df_map['location'] = df_map['address'].apply(lambda x: geocode(x) if x else None)
df_map['lat'] = df_map['location'].apply(lambda loc: loc.latitude if loc else None)
df_map['lon'] = df_map['location'].apply(lambda loc: loc.longitude if loc else None)

# Filter out successful geocodes
df_map = df_map.dropna(subset=['lat', 'lon'])
df_map.head()
""")

map_cell = nbf.v4.new_code_cell("""
# Create Map
if not df_map.empty:
    center_lat = df_map.iloc[0]['lat']
    center_lon = df_map.iloc[0]['lon']
    m = folium.Map(location=[center_lat, center_lon], zoom_start=6)

    for _, row in df_map.iterrows():
        folium.Marker(
            location=[row['lat'], row['lon']],
            popup=row['name'],
            tooltip=f"{row['name']} ({row['review_average']} stars)"
        ).add_to(m)

    display(m)
else:
    print("No locations found to map.")
""")

nb.cells = [text_cell, import_cell, load_data_cell, geocode_cell, map_cell]

with open('jupyter/analysis.ipynb', 'w') as f:
    nbf.write(nb, f)

print("Created jupyter/analysis.ipynb")
