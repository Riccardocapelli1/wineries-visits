# Ingestr uv install
1. 
```
uv venv --python 3.12 && source .venv/bin/activate && uv pip install ingestr
```
2. 
```
source .venv/bin/activate && ingestr --help
```

## usage
```bash
ingestr ingest \
    --source-uri 'csv://data/urbino_wineries.csv' \
    --source-table 'wineries' \
    --dest-uri 'duckdb:///wineries.duckdb' \
    --dest-table 'dest.wineries' \
    --incremental-strategy 'append'
```