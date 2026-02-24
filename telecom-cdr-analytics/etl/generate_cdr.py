import pandas as pd
import random
from faker import Faker
from datetime import timedelta

fake = Faker()

def generate_cdr_records(num_records=100000):
    records = []

    for i in range(num_records):
        start_time = fake.date_time_this_year()
        duration = random.randint(10, 3000)
        end_time = start_time + timedelta(seconds=duration)

        record = {
            "call_id": i,
            "caller_number": fake.msisdn()[:10],
            "receiver_number": fake.msisdn()[:10],
            "call_start_time": start_time,
            "call_end_time": end_time,
            "call_duration": duration,
            "call_type": random.choice(["local", "international"]),
            "tower_id": random.randint(100, 120),
            "imei": ''.join([str(random.randint(0,9)) for _ in range(15)]),
            "imsi": fake.uuid4(),
            "call_cost": round(duration * 0.015, 2),
            "status": random.choice(["completed", "failed"])
        }

        records.append(record)

    return pd.DataFrame(records)


if __name__ == "__main__":
    df = generate_cdr_records()
    df.to_csv("data/raw/cdr_raw.csv", index=False)
    print("CDR dataset generated successfully!")