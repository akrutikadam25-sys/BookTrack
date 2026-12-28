import sqlite3

db = sqlite3.connect("db.sqlite3")
queries = open("reports.sql").read().split(";")
queries.append("""SELECT label AS month,
  total / CAST(strftime('%d', printf('2025-%02d-01', label), '+1 month', '-1 day') AS INTEGER) AS per_day
FROM city_month ORDER BY per_day""")

for q in queries:
    if q.strip():
        print(q.strip())
        for row in db.execute(q):
            print(row)
        print()