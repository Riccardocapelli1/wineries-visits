import streamlit as st
import duckdb
import pandas as pd
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Wineries Explorer", layout="wide")

st.title("🍷 Wineries Explorer")

@st.cache_data
def load_data():
    conn = duckdb.connect('../wineries.duckdb', read_only=True)
    query = """
    SELECT 
        name, 
        reviews_average as review_average, 
        reviews_count as review_count, 
        place_type, 
        website,
        address
    FROM dest.wineries
    """
    df = conn.execute(query).df()
    conn.close()
    return df

data = load_data()

st.subheader("Data Overview")
st.dataframe(data)

st.subheader("Map")

@st.cache_data
def get_locations(addresses):
    geolocator = Nominatim(user_agent="winery_explorer_streamlit")
    geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
    
    locations = []
    # Limit to first 100 for performance/rate limits in this demo
    for addr in addresses[:100]:
        if addr:
            try:
                loc = geocode(addr)
                if loc:
                    locations.append({
                        "address": addr,
                        "lat": loc.latitude,
                        "lon": loc.longitude
                    })
            except:
                pass
    return pd.DataFrame(locations)

if st.checkbox("Show Map (Geocoding might take a moment)", value=True):
    with st.spinner("Geocoding addresses..."):
        loc_df = get_locations(data['address'].unique().tolist())
    
    if not loc_df.empty:
        # Merge back to get names
        map_data = data.merge(loc_df, on='address')
        
        m = folium.Map(location=[map_data['lat'].mean(), map_data['lon'].mean()], zoom_start=6)
        
        for _, row in map_data.iterrows():
            folium.Marker(
                [row['lat'], row['lon']],
                popup=row['name'],
                tooltip=f"{row['name']} - {row['review_average']}⭐"
            ).add_to(m)
        
        st_folium(m, width=800, height=500)
    else:
        st.warning("Could not geocode any addresses.")
