import shutil
import time
import pandas as pd

source_file = "data/processed/fact_cdr.csv"
stream_folder = "data/stream/"

df = pd.read_csv(source_file)

chunk_size = 5000

for i in range(0, len(df), chunk_size):
    chunk = df.iloc[i:i+chunk_size]
    file_name = f"{stream_folder}batch_{i}.csv"
    chunk.to_csv(file_name, index=False)
    print(f"Sent batch {i}")
    time.sleep(5)