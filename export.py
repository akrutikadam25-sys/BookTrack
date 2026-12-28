import sqlite3
import pandas as pd

db = sqlite3.connect("db.sqlite3")
loans = """SELECT b.title, u.username, l.borrowed_at, l.returned_at
FROM library_loan l
JOIN library_book b ON b.id = l.book_id
JOIN auth_user u ON u.id = l.student_id"""

for name, sql in [("loans", loans),
                  ("month_2025", "SELECT * FROM city_month"),
                  ("top_2025", "SELECT * FROM city_top")]:
    pd.read_sql(sql, db).to_csv(name + ".csv", index=False, encoding="utf-8-sig")
print("Done")
