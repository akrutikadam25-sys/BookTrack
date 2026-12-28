from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from .models import Book, Loan

@override_settings(MONGO_URL="")
class PermissionTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user("student", password="x")
        self.librarian = User.objects.create_user("lib", password="x", is_staff=True)
        self.book = Book.objects.create(title="Python", author="A", isbn="1234567890")

    def test_student_can_borrow_once(self):
        self.client.force_login(self.student)
        for _ in range(2):
            self.client.post(f"/book/{self.book.pk}/borrow/")
        self.assertEqual(Loan.objects.count(), 1)

    def test_librarian_cannot_borrow(self):
        self.client.force_login(self.librarian)
        r = self.client.post(f"/book/{self.book.pk}/borrow/")
        self.assertEqual(r.status_code, 403)

    def test_student_cannot_manage_books(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get("/book/add/").status_code, 403)
        self.assertEqual(self.client.post(f"/book/{self.book.pk}/delete/").status_code, 403)

    def test_login_required(self):
        r = self.client.post(f"/book/{self.book.pk}/borrow/")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Loan.objects.count(), 0)
