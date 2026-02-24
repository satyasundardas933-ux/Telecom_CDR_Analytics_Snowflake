import os
import getpass
import snowflake.connector
from dotenv import load_dotenv

load_dotenv("config/config.env")

def get_connection_params():
    params = {
        "user": os.getenv("SNOWFLAKE_USER"),
        "password": os.getenv("SNOWFLAKE_PASSWORD"),
        "account": os.getenv("SNOWFLAKE_ACCOUNT"),
        "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
        "database": os.getenv("SNOWFLAKE_DATABASE"),
        "schema": os.getenv("SNOWFLAKE_SCHEMA")
    }

    passcode = os.getenv("SNOWFLAKE_TOTP_PASSCODE")
    if not passcode:
        passcode = getpass.getpass("Enter Snowflake TOTP passcode: ").strip()

    if passcode:
        params["authenticator"] = "username_password_mfa"
        params["passcode"] = passcode

    return params


conn = snowflake.connector.connect(**get_connection_params())

cs = conn.cursor()

def upload_and_copy(file_path, table_name, target_columns):

    print(f"Uploading {file_path}...")

    # Upload to stage
    cs.execute(f"PUT file://{file_path} @%{table_name} AUTO_COMPRESS=TRUE")

    print("File uploaded to stage.")

    # Copy into table
    columns_sql = ", ".join([f'"{column.upper()}"' for column in target_columns])
    select_sql = ", ".join([f"${index}" for index in range(1, len(target_columns) + 1)])

    cs.execute(f"""
        COPY INTO {table_name} ({columns_sql})
        FROM (
            SELECT {select_sql}
            FROM @%{table_name}
        )
        FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY='"')
    """)

    print(f"{table_name} loaded successfully.\n")


if __name__ == "__main__":

    table_column_mapping = {
        "DIM_CUSTOMER": ["phone_number", "imsi", "imei", "customer_key"],
        "DIM_TIME": ["date", "hour", "day", "month", "year", "time_key"],
        "DIM_TOWER": ["tower_id", "region", "tower_key"],
        "FACT_CDR": ["call_id", "caller_key", "receiver_key", "time_key", "tower_key", "call_duration", "call_cost", "status"]
    }

    upload_and_copy("data/processed/dim_customer.csv", "DIM_CUSTOMER", table_column_mapping["DIM_CUSTOMER"])
    upload_and_copy("data/processed/dim_time.csv", "DIM_TIME", table_column_mapping["DIM_TIME"])
    upload_and_copy("data/processed/dim_tower.csv", "DIM_TOWER", table_column_mapping["DIM_TOWER"])
    upload_and_copy("data/processed/fact_cdr.csv", "FACT_CDR", table_column_mapping["FACT_CDR"])

    cs.close()
    conn.close()

    print("All tables loaded successfully.")