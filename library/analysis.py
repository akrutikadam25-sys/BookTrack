"""SQL fetches the data, pandas analyses it."""
import pandas as pd
from django.db import connection

SQL = """SELECT b.title, u.username, l.borrowed_at, l.returned_at
FROM library_loan l
JOIN library_book b ON b.id = l.book_id
JOIN auth_user u ON u.id = l.student_id"""

def report():
    with connection.cursor() as c:
        c.execute(SQL)
        df = pd.DataFrame(c.fetchall(), columns=[d[0] for d in c.description])
    if df.empty:
        return {"total": 0}
    start = pd.to_datetime(df.borrowed_at, utc=True)
    end = pd.to_datetime(df.returned_at, utc=True)
    days = (end - start).dt.days.mean()
    month = start.dt.strftime("%Y-%m").value_counts().sort_index()
    return {"total": len(df), "active": int(end.isna().sum()),
        "avg_days": None if pd.isna(days) else round(days, 1),
        "charts": [(name, list(s.items()), int(s.max())) for name, s in [
            ("Borrows per month", month),
            ("Top 5 books", df.title.value_counts().head()),
            ("Top 5 students", df.username.value_counts().head())]]}

def city_report():
    """Real 2025 data, empty until load_2025 has been run."""
    tables = connection.introspection.table_names()
    charts = []
    for table, name, order in [("city_month", "Checkouts by month", "CAST(label AS INTEGER)"),
                               ("city_top", "Top 10 books", "total DESC")]:
        if table in tables:
            with connection.cursor() as c:
                c.execute(f"SELECT label, total FROM {table} ORDER BY {order}")
                rows = c.fetchall()
            if rows:
                charts.append((name, rows, max(n for _, n in rows)))
    return charts
