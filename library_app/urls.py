from django.urls import path

from . import views

urlpatterns = [
      path('', views.index, name='index'),
    path('books/', views.books, name='books'),
    path('members/', views.members, name='members'),
    path('transactions/', views.transactions, name='transactions'),
    path('issue/', views.issue_book, name='issue_book'),
    path('return/<int:trans_id>/', views.return_book, name='return_book'),
    path('import/', views.import_books, name='import_books'),
    path('books/delete/<int:book_id>/', views.delete_book, name='delete_book'),
]
