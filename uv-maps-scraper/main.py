import logging
from typing import List, Optional
from playwright.sync_api import sync_playwright, Page
from dataclasses import dataclass, asdict
import pandas as pd
import argparse
import platform
import time
import os

@dataclass
class Place:
    """Struttura dati per memorizzare le informazioni di un luogo"""
    name: str = ""
    address: str = ""
    website: str = ""
    phone_number: str = ""
    reviews_count: Optional[int] = None
    reviews_average: Optional[float] = None
    store_shopping: str = "No"
    in_store_pickup: str = "No"
    store_delivery: str = "No"
    place_type: str = ""
    opens_at: str = ""
    introduction: str = ""

def setup_logging():
    """Configura il sistema di logging per monitorare l'esecuzione"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
    )

def extract_text(page: Page, xpath: str) -> str:
    """
    Estrae il testo da un elemento della pagina usando XPath
    
    Args:
        page: Oggetto Page di Playwright
        xpath: Percorso XPath dell'elemento
        
    Returns:
        Testo estratto o stringa vuota se non trovato
    """
    try:
        locator = page.locator(xpath)
        if locator.count() > 0:
            return locator.first.inner_text()
    except Exception as e:
        logging.warning(f"Failed to extract text for xpath {xpath}: {e}")
    return ""

def extract_place(page: Page) -> Place:
    """
    Estrae tutte le informazioni di un luogo dalla pagina di dettaglio
    
    Args:
        page: Oggetto Page di Playwright
        
    Returns:
        Oggetto Place con tutte le informazioni estratte
    """
    # Definizione di tutti gli XPath per i vari elementi della pagina
    name_xpath = '//div[@class="TIHn2 "]//h1[@class="DUwDvf lfPIob"]'
    address_xpath = '//button[@data-item-id="address"]//div[contains(@class, "fontBodyMedium")]'
    website_xpath = '//a[@data-item-id="authority"]//div[contains(@class, "fontBodyMedium")]'
    phone_number_xpath = '//button[contains(@data-item-id, "phone:tel:")]//div[contains(@class, "fontBodyMedium")]'
    reviews_count_xpath = '//div[@class="TIHn2 "]//div[@class="fontBodyMedium dmRWX"]//div//span//span//span[@aria-label]'
    reviews_average_xpath = '//div[@class="TIHn2 "]//div[@class="fontBodyMedium dmRWX"]//div//span[@aria-hidden]'
    info1 = '//div[@class="LTs0Rc"][1]'
    info2 = '//div[@class="LTs0Rc"][2]'
    info3 = '//div[@class="LTs0Rc"][3]'
    opens_at_xpath = '//button[contains(@data-item-id, "oh")]//div[contains(@class, "fontBodyMedium")]'
    opens_at_xpath2 = '//div[@class="MkV9"]//span[@class="ZDu9vd"]//span[2]'
    place_type_xpath = '//div[@class="LBgpqf"]//button[@class="DkEaL "]'
    intro_xpath = '//div[@class="WeS02d fontBodyMedium"]//div[@class="PYvSYb "]'

    # Inizializza l'oggetto Place
    place = Place()
    
    # Estrazione dei dati di base
    place.name = extract_text(page, name_xpath)
    place.address = extract_text(page, address_xpath)
    place.website = extract_text(page, website_xpath)
    place.phone_number = extract_text(page, phone_number_xpath)
    place.place_type = extract_text(page, place_type_xpath)
    place.introduction = extract_text(page, intro_xpath) or "None Found"

    # Estrazione e parsing del numero di recensioni
    reviews_count_raw = extract_text(page, reviews_count_xpath)
    if reviews_count_raw:
        try:
            temp = reviews_count_raw.replace('\xa0', '').replace('(','').replace(')','').replace(',','')
            place.reviews_count = int(temp)
        except Exception as e:
            logging.warning(f"Failed to parse reviews count: {e}")
    
    # Estrazione e parsing della media delle recensioni
    reviews_avg_raw = extract_text(page, reviews_average_xpath)
    if reviews_avg_raw:
        try:
            temp = reviews_avg_raw.replace(' ','').replace(',','.')
            place.reviews_average = float(temp)
        except Exception as e:
            logging.warning(f"Failed to parse reviews average: {e}")
    
    # Estrazione delle informazioni sul negozio (shopping, pickup, delivery)
    for idx, info_xpath in enumerate([info1, info2, info3]):
        info_raw = extract_text(page, info_xpath)
        if info_raw:
            temp = info_raw.split('Â·')
            if len(temp) > 1:
                check = temp[1].replace("\n", "").lower()
                if 'shop' in check:
                    place.store_shopping = "Yes"
                if 'pickup' in check:
                    place.in_store_pickup = "Yes"
                if 'delivery' in check:
                    place.store_delivery = "Yes"
    
    # Estrazione degli orari di apertura
    opens_at_raw = extract_text(page, opens_at_xpath)
    if opens_at_raw:
        opens = opens_at_raw.split('â‹…')
        if len(opens) > 1:
            place.opens_at = opens[1].replace("\u202f","")
        else:
            place.opens_at = opens_at_raw.replace("\u202f","")
    else:
        # Tentativo con XPath alternativo se il primo non funziona
        opens_at2_raw = extract_text(page, opens_at_xpath2)
        if opens_at2_raw:
            opens = opens_at2_raw.split('â‹…')
            if len(opens) > 1:
                place.opens_at = opens[1].replace("\u202f","")
            else:
                place.opens_at = opens_at2_raw.replace("\u202f","")
    
    return place

def scrape_places(search_for: str, total: int) -> List[Place]:
    """
    Funzione principale per lo scraping dei luoghi da Google Maps
    
    Args:
        search_for: Query di ricerca
        total: Numero massimo di risultati da estrarre
        
    Returns:
        Lista di oggetti Place con i dati estratti
    """
    setup_logging()
    places: List[Place] = []
    
    with sync_playwright() as p:
        # Configurazione e avvio del browser
        if platform.system() == "Windows":
            browser_path = r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
            browser = p.chromium.launch(executable_path=browser_path, headless=False)
        else:
            browser = p.chromium.launch(headless=False)
        
        page = browser.new_page()
        
        try:
            # Navigazione a Google Maps e ricerca
            logging.info("Opening Google Maps...")
            page.goto("https://www.google.com/maps/@32.9817464,70.1930781,3.67z?", timeout=60000)
            page.wait_for_timeout(1000)
            
            # Inserimento della query di ricerca
            logging.info(f"Searching for: {search_for}")
            page.locator('//input[@id="searchboxinput"]').fill(search_for)
            page.keyboard.press("Enter")
            
            # Attesa che i risultati appaiano
            page.wait_for_selector('//a[contains(@href, "https://www.google.com/maps/place")]')
            page.hover('//a[contains(@href, "https://www.google.com/maps/place")]')
            
            # FASE 1: Scorrimento completo della lista fino alla fine
            logging.info("Starting to scroll through all results...")
            end_of_list_reached = False
            scroll_iteration = 0
            
            while not end_of_list_reached:
                scroll_iteration += 1
                logging.info(f"Scroll iteration {scroll_iteration}...")
                
                # Scrolla verso il basso nella lista dei risultati
                page.mouse.wheel(0, 10000)
                
                # Pausa di 4 secondi per permettere il caricamento dei nuovi risultati
                logging.info("Waiting 4 seconds for results to load...")
                page.wait_for_timeout(4000)
                
                # Verifica se abbiamo raggiunto la fine dell'elenco
                page_content = page.content()
                if "Hai raggiunto la fine dell'elenco." in page_content:
                    end_of_list_reached = True
                    logging.info("Reached the end of the list! ('Hai raggiunto la fine dell'elenco.' found)")
                
                # Conta i risultati attualmente visibili (per informazione)
                current_count = page.locator('//a[contains(@href, "https://www.google.com/maps/place")]').count()
                logging.info(f"Currently visible results: {current_count}")
            
            # FASE 2: Ritorno all'inizio della lista
            logging.info("Scrolling back to the beginning of the list...")
            
            # Scrolla verso l'alto per tornare all'inizio
            for i in range(15):
                page.mouse.wheel(0, -10000)
                page.wait_for_timeout(300)
                logging.info(f"Scrolling up... {i+1}/15")
            
            # Pausa per stabilizzare la pagina
            page.wait_for_timeout(2000)
            
            # FASE 3: Estrazione dei dati dai primi N risultati
            logging.info(f"Starting extraction of up to {total} places...")
            
            # Ottiene tutti i listing disponibili e prende solo i primi N
            all_listings = page.locator('//a[contains(@href, "https://www.google.com/maps/place")]').all()
            total_available = len(all_listings)
            total_to_extract = min(total, total_available)
            
            logging.info(f"Total available listings: {total_available}")
            logging.info(f"Will extract: {total_to_extract} listings")
            
            # Prepara i listing da cliccare (prende il parent element)
            listings = [listing.locator("xpath=..") for listing in all_listings[:total_to_extract]]
            
            # Itera su ogni listing per estrarre i dati
            for idx, listing in enumerate(listings):
                try:
                    logging.info(f"Processing listing {idx+1}/{len(listings)}...")
                    
                    # Clicca sul listing per aprire i dettagli
                    listing.click()
                    
                    # Attende che il nome del luogo sia caricato
                    page.wait_for_selector('//div[@class="TIHn2 "]//h1[@class="DUwDvf lfPIob"]', timeout=10000)
                    
                    # Pausa per permettere il caricamento completo dei dettagli
                    time.sleep(1.5)
                    
                    # Estrae tutti i dati del luogo
                    place = extract_place(page)
                    
                    # Verifica che il luogo abbia almeno un nome
                    if place.name:
                        places.append(place)
                        logging.info(f"✓ Extracted {idx+1}/{len(listings)}: {place.name}")
                    else:
                        logging.warning(f"✗ No name found for listing {idx+1}, skipping.")
                        
                except Exception as e:
                    logging.warning(f"✗ Failed to extract listing {idx+1}: {e}")
                    
        finally:
            # Chiusura del browser
            logging.info("Closing browser...")
            #browser.close()
    
    return places

def save_places_to_csv(places: List[Place], output_path: str = "result.csv", append: bool = False):
    """
    Salva la lista di luoghi in un file CSV
    
    Args:
        places: Lista di oggetti Place da salvare
        output_path: Percorso del file CSV di output
        append: Se True, aggiunge i dati al file esistente invece di sovrascriverlo
    """
    # Converte la lista di oggetti Place in un DataFrame pandas
    df = pd.DataFrame([asdict(place) for place in places])
    
    if not df.empty:
        # Rimuove le colonne che hanno un solo valore unico (non informative)
        for column in df.columns:
            if df[column].nunique() == 1:
                df.drop(column, axis=1, inplace=True)
        
        # Determina se il file esiste già
        file_exists = os.path.isfile(output_path)
        
        # Modalità di scrittura: append o write
        mode = "a" if append else "w"
        
        # Scrive l'header solo se non stiamo facendo append o se il file non esiste
        header = not (append and file_exists)
        
        # Salva il DataFrame nel file CSV
        df.to_csv(output_path, index=False, mode=mode, header=header)
        logging.info(f"✓ Saved {len(df)} places to {output_path} (append={append})")
    else:
        logging.warning("✗ No data to save. DataFrame is empty.")

def main():
    """Funzione principale che gestisce gli argomenti da linea di comando"""
    # Configurazione degli argomenti da linea di comando
    parser = argparse.ArgumentParser(description="Google Maps scraper for extracting place information")
    parser.add_argument("-s", "--search", type=str, help="Search query for Google Maps")
    parser.add_argument("-t", "--total", type=int, help="Total number of results to scrape")
    parser.add_argument("-o", "--output", type=str, default="result.csv", help="Output CSV file path")
    parser.add_argument("--append", action="store_true", help="Append results to the output file instead of overwriting")
    
    # Parsing degli argomenti
    args = parser.parse_args()
    
    # Valori di default se non specificati
    search_for = args.search or "turkish stores in toronto Canada"
    total = args.total or 1
    output_path = args.output
    append = args.append
    
    # Esecuzione dello scraping
    logging.info("="*50)
    logging.info("Starting Google Maps Scraper")
    logging.info("="*50)
    
    places = scrape_places(search_for, total)
    
    # Salvataggio dei risultati
    save_places_to_csv(places, output_path, append=append)
    
    logging.info("="*50)
    logging.info(f"Scraping completed! Total places extracted: {len(places)}")
    logging.info("="*50)

if __name__ == "__main__":
    main()