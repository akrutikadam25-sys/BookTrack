import random
from datetime import timedelta
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from library.models import Book, Loan

class Command(BaseCommand):
    help = "Add dummy books, students and loans"

    def handle(self, *args, **options):
        books = [Book.objects.get_or_create(isbn=f"{i:010d}", defaults={"title": t, "author": "Demo", "copies": 3})[0]
                 for i, t in enumerate(["Python Basics", "SQL Guide", "MongoDB Intro", "Statistics", "Web Design", "Algorithms"], 1)]
        students = [User.objects.get_or_create(username=f"student{i}")[0] for i in range(1, 9)]
        for u in students:
            u.set_password("demo12345")
            u.save()
        if Loan.objects.exists():
            return
        for _ in range(80):
            loan = Loan.objects.create(student=random.choice(students), book=random.choice(books))
            start = timezone.now() - timedelta(days=random.randint(20, 180))
            Loan.objects.filter(pk=loan.pk).update(borrowed_at=start,
                returned_at=start + timedelta(days=random.randint(1, 15)))
