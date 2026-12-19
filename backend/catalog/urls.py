from django.urls import path

from .views import BookSearchView, BookDetailView


app_name = "catalog"

urlpatterns = [
    path(
        "search/",
        BookSearchView.as_view(),
        name="search"
    ),
    path(
        "books/<int:pk>/",
        BookDetailView.as_view(),
        name="book-detail"
    ),
]