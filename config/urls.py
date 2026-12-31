from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from library import views as v

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("", v.books, name="books"),
    path("book/add/", v.edit_book, name="add"),
    path("book/<int:pk>/edit/", v.edit_book, name="edit"),
    path("book/<int:pk>/delete/", v.delete_book, name="delete"),
    path("book/<int:pk>/borrow/", v.borrow, name="borrow"),
    path("analysis/", v.analysis, name="analysis"),
    path("register/", v.register, name="register"),
    path("activity/", v.activity, name="activity"),
    path("loans/", v.loans, name="loans"),
    path("loans/<int:pk>/return/", v.return_book, name="return"),
]
