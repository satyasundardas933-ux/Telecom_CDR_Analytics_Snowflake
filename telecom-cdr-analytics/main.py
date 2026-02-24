from etl.extract import extract_raw_data
from etl.transform import transform_data
from etl.load import save_processed

def run_etl():
    raw_df = extract_raw_data()
    customers, time_dim, tower_dim, fact = transform_data(raw_df)
    save_processed(customers, time_dim, tower_dim, fact)

if __name__ == "__main__":
    run_etl()
    print("ETL Pipeline Executed Successfully!")