#!/bin/bash

# Verifica che uv sia installato
if ! command -v uv &> /dev/null; then
    echo "Errore: uv non è installato"
    exit 1
fi

# Directory contenente i file CSV
DATA_DIR="data"

# Verifica che la directory esista
if [ ! -d "$DATA_DIR" ]; then
    echo "Errore: la directory '$DATA_DIR' non esiste."
    exit 1
fi

# Itera su tutti i file CSV nella directory
for csv_file in "$DATA_DIR"/*.csv; do
    # Verifica che il file esista (nel caso la directory sia vuota)
    if [ ! -f "$csv_file" ]; then
        echo "Nessun file CSV trovato in '$DATA_DIR'"
        exit 1
    fi
    
    # Estrae il nome del file senza estensione e percorso
    filename=$(basename "$csv_file" .csv)
    
    # Estrae la parte "object" dal nome del file (es. wineries da trento_wineries)
    object_name=$(echo "$filename" | sed 's/^[^_]*_//')
    
    echo "Elaborazione: $filename"
    echo "Object name: $object_name"
    
    # Esegue il comando ingestr con uv
    echo """
uv run ingestr ingest \
--source-uri "csv://$csv_file" \
--source-table "$object_name" \
--dest-uri 'duckdb:///wineries.duckdb' \
--dest-table "dest.$object_name" \
--incremental-strategy 'append'
    """
    uv run ingestr ingest \
        --source-uri "csv://$csv_file" \
        --source-table "$object_name" \
        --dest-uri 'duckdb:///wineries.duckdb' \
        --dest-table "dest.$object_name" \
        --incremental-strategy 'append'
    
    # Verifica se il comando è riuscito
    if [ $? -eq 0 ]; then
        echo "✓ Completato: $filename"
    else
        echo "✗ Errore durante l'elaborazione di: $filename"
    fi
    
    echo "---"
done

echo "Elaborazione terminata!"