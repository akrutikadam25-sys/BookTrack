# BookTrack: Library App and Data Analysis

A Django library management app with an analysis of Seattle Public Library checkout data.

![Dashboard](dashboard.png)

## Librarian dashboard (web app, sample data)

![App dashboard](app-dashboard.png)

## Tools
Python, Django, pandas, SQL (SQLite), MongoDB, Power BI

## Features
- Separate student and librarian permissions for borrowing and catalogue management
- Loan records in SQL; search history in MongoDB, including searches with no result
- Power BI dashboard built from 2024 and 2025 open checkout data
- Due dates with late-return marking (14 days)
- Student registration page
- Activity history for book changes
- Search history with the user's name

## Insights (Seattle Public Library)
- 9.51 million checkouts in 2025, 14.3% more than in 2024.
- Much of that growth comes from a low 2024 base: a ransomware attack in May 2024 took library systems offline for weeks.
- Digital items made up 63.9% of 2025 checkouts.
- February had the lowest monthly total, but May had the lowest daily average.

## Run
    python -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python manage.py makemigrations library
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py seed          # dummy students and loans
    python manage.py load_2025     # needs internet
    python manage.py runserver

MongoDB should be running on localhost:27017. For the dashboard data, run `python export.py` and `python export_extra.py`, then open `BookTrack.pbix`.

## Data
- Seattle Public Library, "Checkouts by Title" (data.seattle.gov, id tmmm-ytt6).
- The students and loans inside the app are randomly generated sample data.
