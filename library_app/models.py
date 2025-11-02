from django.db import models
from django.utils import timezone
from decimal import Decimal

class Book(models.Model):
    api_book_id = models.CharField(max_length=50, blank=True, null=True)  # e.g., from API: "39763"
    title = models.CharField(max_length=255)
    authors = models.CharField(max_length=255)  # Changed from “author” to “authors”
    isbn = models.CharField(max_length=20, blank=True)
    isbn13 = models.CharField(max_length=20, blank=True)
    language_code = models.CharField(max_length=10, blank=True)
    num_pages = models.IntegerField(default=0)  # renamed from “pages”
    publisher = models.CharField(max_length=255, blank=True)
    stock = models.IntegerField(default=0)
    average_rating = models.FloatField(blank=True, null=True)
    ratings_count = models.IntegerField(blank=True, null=True)
    text_reviews_count = models.IntegerField(blank=True, null=True)
    publication_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} by {self.authors}"

class Member(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    outstanding_debt = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.name} ({self.email})"

class Transaction(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    issue_date = models.DateTimeField(default=timezone.now)
    return_date = models.DateTimeField(blank=True, null=True)
    rent_fee = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return f"{self.book.title} issued to {self.member.name} on {self.issue_date.strftime('%Y-%m-%d')}"

    class Meta:
        ordering = ['-issue_date']
