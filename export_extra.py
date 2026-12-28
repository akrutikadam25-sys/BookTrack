from urllib.parse import urlencode
import truststore
import pandas as pd

truststore.inject_into_ssl()
query = {
    "$select": "checkoutyear, checkoutmonth, usageclass, materialtype, sum(checkouts) AS total",
    "$where": "checkoutyear in (2024, 2025)",
    "$group": "checkoutyear, checkoutmonth, usageclass, materialtype",
    "$limit": 50000,
}
print("Downloading, please wait...")
df = pd.read_csv("https://data.seattle.gov/resource/tmmm-ytt6.csv?" + urlencode(query))
df.to_csv("types.csv", index=False, encoding="utf-8-sig")
print("Done:", len(df), "rows")
