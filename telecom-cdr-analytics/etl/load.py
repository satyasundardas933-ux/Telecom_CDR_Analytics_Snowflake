import logging

logging.basicConfig(level=logging.INFO)

def save_processed(customers, time_dim, tower_dim, fact):

    customers.to_csv("data/processed/dim_customer.csv", index=False)
    time_dim.to_csv("data/processed/dim_time.csv", index=False)
    tower_dim.to_csv("data/processed/dim_tower.csv", index=False)
    fact.to_csv("data/processed/fact_cdr.csv", index=False)

    logging.info("Processed data saved successfully.")