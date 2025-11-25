import pandas as pd
import numpy as np
import os
import pyarrow as pa
import fastparquet as fp


def generate_data():
    path = "../app/data"
    os.makedirs(path, exist_ok=True)

    data_field_identifiers = [
        "market_capitalization",
        "prices",
        "volume",
        "adtv_3_month"
    ]

    # 1000 Securities, Daily data 2020-2025
    securities = list(map(str, range(1000)))
    dates = pd.date_range("2020-01-01", "2025-01-22")

    print(f"Generating Parquet files in '{path}/'...")

    for field in data_field_identifiers:
        data = np.random.uniform(low=1, high=100, size=(len(dates), len(securities)))
        df = pd.DataFrame(data,
                          index=dates,
                          columns=securities)
        df.to_parquet(f"{path}/{field}.parquet")


if __name__ == "__main__":
    generate_data()