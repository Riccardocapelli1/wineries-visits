import duckdb
import pandas as pd
import glob
import os

def seed():
    # Connect to DuckDB
    con = duckdb.connect('wineries.duckdb')
    
    # List all CSVs
    csv_files = glob.glob('data/*.csv')
    
    dfs = []
    for f in csv_files:
        try:
            df = pd.read_csv(f)
            # Add source filename just in case
            df['_source_file'] = os.path.basename(f)
            dfs.append(df)
        except Exception as e:
            print(f"Error reading {f}: {e}")
            
    if not dfs:
        print("No CSV files found.")
        return

    # Concatenate all
    full_df = pd.concat(dfs, ignore_index=True)
    
    # Standardize columns if needed (based on previous head outputs, they look consistent)
    # Ensure columns exist: name, reviews_average, reviews_count, place_type, website
    
    # Rename columns if needed to match user request exact names?
    # User asked for: name, review_average, review_count, place_type, website
    # CSV has: reviews_average, reviews_count
    # I will verify headers in the combined DF
    print("Columns:", full_df.columns)
    
    # Write to table 'wineries'
    con.execute("CREATE OR REPLACE TABLE wineries AS SELECT * FROM full_df")
    
    print(f"Seeded {len(full_df)} rows into 'wineries' table.")
    print(con.sql("SELECT count(*) FROM wineries").fetchall())
    con.close()

if __name__ == "__main__":
    seed()
