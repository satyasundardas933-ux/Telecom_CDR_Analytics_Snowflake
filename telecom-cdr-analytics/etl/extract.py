import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)

def extract_raw_data(path="data/raw/cdr_raw.csv"):
    try:
        df = pd.read_csv(path)
        logging.info("Raw data extracted successfully.")
        return df
    except Exception as e:
        logging.error(f"Extraction failed: {e}")
        raise