from datetime import timedelta
from django.conf import settings
from django.utils import timezone
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=13, unique=True,
        validators=[RegexValidator(r"^(\d{10}|\d{13})$", "ISBN must be 10 or 13 digits.")])
    copies = models.PositiveIntegerField(default=1)  # total owned

    def available(self):
        return self.copies - self.loan_set.filter(returned_at=None).count()

    def __str__(self):
        return self.title

class Loan(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    book = models.ForeignKey(Book, on_delete=models.PROTECT)
    borrowed_at = models.DateTimeField(auto_now_add=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    @property
    def due_at(self):
        return self.borrowed_at + timedelta(days=14)

    @property
    def is_late(self):
        return (self.returned_at or timezone.now()) > self.due_at

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "book"],
            condition=Q(returned_at=None), name="one_active_loan")]

class BookLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=10)
    title = models.CharField(max_length=200)
    at = models.DateTimeField(auto_now_add=True)
