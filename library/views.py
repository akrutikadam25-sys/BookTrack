from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .analysis import city_report, report
from .forms import BookForm
from .models import Book, BookLog, Loan
from .mongo import log_search, recent_searches, top_searches

def require_librarian(user):  # librarian = staff user
    if not user.is_staff:
        raise PermissionDenied

@login_required
def books(request):
    q = request.GET.get("q", "").strip()
    items = Book.objects.order_by("title")
    if q:
        items = items.filter(Q(title__icontains=q) | Q(author__icontains=q) | Q(isbn=q))
        log_search(q, items.count(), request.user.username)
    top = top_searches() if request.user.is_staff else []
    return render(request, "books.html", {"books": items, "q": q, "top": top})

@login_required
def edit_book(request, pk=None):
    require_librarian(request.user)
    book = get_object_or_404(Book, pk=pk) if pk else None
    form = BookForm(request.POST or None, instance=book)
    if form.is_valid():
        saved = form.save()
        BookLog.objects.create(user=request.user, action="edited" if pk else "added", title=saved.title)
        return redirect("books")
    return render(request, "form.html", {"form": form})

@login_required
@require_POST
def delete_book(request, pk):
    require_librarian(request.user)
    try:
        book = get_object_or_404(Book, pk=pk)
        title = book.title
        book.delete()
        BookLog.objects.create(user=request.user, action="deleted", title=title)
    except ProtectedError:
        messages.error(request, "This book has loan records, so it cannot be deleted.")
    return redirect("books")

@login_required
@require_POST
def borrow(request, pk):
    if request.user.is_staff:
        raise PermissionDenied
    with transaction.atomic():  # lock the row so two students cannot take the last copy
        book = get_object_or_404(Book.objects.select_for_update(), pk=pk)
        if Loan.objects.filter(student=request.user, book=book, returned_at=None).exists():
            messages.error(request, "You already have this book.")
        elif book.available() < 1:
            messages.error(request, "No copies available.")
        else:
            Loan.objects.create(student=request.user, book=book)
            messages.success(request, f"Borrowed {book.title}.")
    return redirect("books")

@login_required
def loans(request):
    items = Loan.objects.select_related("book", "student").order_by("-borrowed_at")
    if not request.user.is_staff:
        items = items.filter(student=request.user)
    return render(request, "loans.html", {"loans": items})

@login_required
@require_POST
def return_book(request, pk):
    loans = Loan.objects.filter(returned_at=None)
    if not request.user.is_staff:
        loans = loans.filter(student=request.user)
    loan = get_object_or_404(loans, pk=pk)
    loan.returned_at = timezone.now()
    loan.save()
    return redirect("loans")

@login_required
def analysis(request):
    require_librarian(request.user)
    data = report()
    data["missed"] = top_searches({"results": 0})
    data["city"] = city_report()
    return render(request, "analysis.html", data)

def register(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())  # new users are students (not staff)
        return redirect("books")
    return render(request, "registration/register.html", {"form": form})

@login_required
def activity(request):
    require_librarian(request.user)
    return render(request, "activity.html", {"logs": BookLog.objects.select_related("user").order_by("-at")[:50],
                                             "searches": recent_searches()})
