CREATE TABLE DIM_CUSTOMER (
    customer_key INTEGER AUTOINCREMENT,
    phone_number VARCHAR(20),
    imsi VARCHAR(50),
    imei VARCHAR(50)
);

CREATE TABLE DIM_TIME (
    time_key INTEGER AUTOINCREMENT,
    date DATE,
    hour INTEGER,
    day INTEGER,
    month INTEGER,
    year INTEGER
);

CREATE TABLE DIM_TOWER (
    tower_key INTEGER AUTOINCREMENT,
    tower_id INTEGER,
    region VARCHAR(50)
);

CREATE TABLE FACT_CDR (
    call_id INTEGER,
    caller_key INTEGER,
    receiver_key INTEGER,
    time_key INTEGER,
    tower_key INTEGER,
    call_duration INTEGER,
    call_cost FLOAT,
    status VARCHAR(20)
);