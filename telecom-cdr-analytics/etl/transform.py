import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)

def transform_data(df):

    logging.info("Starting transformation...")

    # Remove duplicates
    df = df.drop_duplicates(subset=["call_id"])

    # Convert datetime
    df["call_start_time"] = pd.to_datetime(df["call_start_time"])
    
    customers = pd.concat([
        df[["caller_number", "imsi", "imei"]].rename(columns={"caller_number": "phone_number"}),
        df[["receiver_number"]].rename(columns={"receiver_number": "phone_number"})
    ])

    customers = customers.drop_duplicates().reset_index(drop=True)
    customers["customer_key"] = customers.index + 1

    df["date"] = df["call_start_time"].dt.date
    df["hour"] = df["call_start_time"].dt.hour
    df["day"] = df["call_start_time"].dt.day
    df["month"] = df["call_start_time"].dt.month
    df["year"] = df["call_start_time"].dt.year

    time_dim = df[["date", "hour", "day", "month", "year"]].drop_duplicates().reset_index(drop=True)
    time_dim["time_key"] = time_dim.index + 1

    tower_dim = df[["tower_id"]].drop_duplicates().reset_index(drop=True)
    tower_dim["region"] = tower_dim["tower_id"].apply(lambda x: f"Region_{x%5}")
    tower_dim["tower_key"] = tower_dim.index + 1

    fact = df.copy()

    # Map caller_key
    fact = fact.merge(customers[["customer_key", "phone_number"]],
                      left_on="caller_number",
                      right_on="phone_number",
                      how="left").rename(columns={"customer_key": "caller_key"}).drop(columns=["phone_number"])

    # Map receiver_key
    fact = fact.merge(customers[["customer_key", "phone_number"]],
                      left_on="receiver_number",
                      right_on="phone_number",
                      how="left").rename(columns={"customer_key": "receiver_key"}).drop(columns=["phone_number"])

    # Map time_key
    fact = fact.merge(time_dim,
                      on=["date", "hour", "day", "month", "year"],
                      how="left")

    # Map tower_key
    fact = fact.merge(tower_dim[["tower_key", "tower_id"]],
                      on="tower_id",
                      how="left")

    # Select final fact columns
    fact_table = fact[[
        "call_id",
        "caller_key",
        "receiver_key",
        "time_key",
        "tower_key",
        "call_duration",
        "call_cost",
        "status"
    ]]

    logging.info("Transformation completed.")

    return customers, time_dim, tower_dim, fact_table