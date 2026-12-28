import truststore
truststore.inject_into_ssl()
"""Download real 2025 Seattle Public Library totals into two SQL tables."""
from urllib.parse import urlencode
import pandas as pd
from django.core.management.base import BaseCommand
from django.db import connection, transaction

URL = "https://data.seattle.gov/resource/tmmm-ytt6.csv?"

def fetch(**query):
    return pd.read_csv(URL + urlencode({"$" + k: v for k, v in query.items()}))

class Command(BaseCommand):
    def handle(self, *args, **options):
        monthly = fetch(select="checkoutmonth, sum(checkouts) AS total",
            where="checkoutyear=2025", group="checkoutmonth", order="checkoutmonth")
        top = fetch(select="title, sum(checkouts) AS total",
            where="checkoutyear=2025 AND materialtype='BOOK'", group="title",
            order="total DESC", limit=10)
        with transaction.atomic(), connection.cursor() as c:
            for table, df in [("city_month", monthly), ("city_top", top)]:
                c.execute(f"CREATE TABLE IF NOT EXISTS {table} (label TEXT, total INTEGER)")
                c.execute(f"DELETE FROM {table}")
                c.executemany(f"INSERT INTO {table} VALUES (%s, %s)",
                    [(str(a), int(b)) for a, b in df.values.tolist()])
        self.stdout.write(f"Saved {len(monthly)} months and {len(top)} titles.")
