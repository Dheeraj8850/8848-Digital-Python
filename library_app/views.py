from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Book, Member, Transaction
from datetime import datetime
import requests
from decimal import Decimal
from django.db.models import Q

def index(request):
    context = {
        'total_books': Book.objects.count(),
        'total_members': Member.objects.count(),
        'issued_books': Transaction.objects.filter(return_date__isnull=True).count()
    }
    return render(request, 'library_app/index.html', context)

# ---------------- BOOKS ----------------
def books(request):
    q = request.GET.get('q', '')
    if q:
        books_list = Book.objects.filter(
            Q(title__icontains=q) | Q(authors__icontains=q)
        )
    else:
        books_list = Book.objects.all()

    if request.method == 'POST':
        Book.objects.create(
            title=request.POST['title'],
            authors=request.POST['author'],
            isbn=request.POST.get('isbn', ''),
            isbn13=request.POST.get('isbn13', ''),
            language_code=request.POST.get('language_code', ''),
            num_pages=int(request.POST.get('pages', 0)),
            publisher=request.POST.get('publisher', ''),
            stock=int(request.POST.get('stock', 1))
        )
        messages.success(request, "Book added successfully!")
        return redirect('books')

    return render(request, 'library_app/books.html', {'books': books_list, 'q': q})

# ---------------- MEMBERS ----------------
def members(request):
    if request.method == 'POST':
        Member.objects.create(
            name=request.POST['name'],
            email=request.POST['email']
        )
        messages.success(request, "Member added successfully!")
        return redirect('members')

    return render(request, 'library_app/members.html', {'members': Member.objects.all()})

# ---------------- TRANSACTIONS ----------------
def transactions(request):
    context = {
        'tx': Transaction.objects.select_related('book', 'member').all(),
        'books': Book.objects.all(),
        'members': Member.objects.all()
    }
    return render(request, 'library_app/transactions.html', context)

def issue_book(request):
    if request.method != 'POST':
        return redirect('transactions')
    member = get_object_or_404(Member, id=request.POST['member_id'])
    book = get_object_or_404(Book, id=request.POST['book_id'])

    if member.outstanding_debt > Decimal('500.00'):
        messages.error(request, "Member owes more than ₹500!")
        return redirect('transactions')
    if book.stock < 1:
        messages.error(request, "Book not available!")
        return redirect('transactions')

    book.stock -= 1
    book.save()
    Transaction.objects.create(member=member, book=book)
    messages.success(request, "Book issued successfully!")
    return redirect('transactions')

def return_book(request, trans_id):
    t = get_object_or_404(Transaction, id=trans_id)
    if t.return_date:
        messages.warning(request, "Book already returned.")
        return redirect('transactions')

    t.return_date = datetime.now()
    rent_fee = Decimal('50.00')
    t.rent_fee = rent_fee
    t.member.outstanding_debt += rent_fee
    t.member.save()
    t.book.stock += 1
    t.book.save()
    t.save()

    messages.success(request, f"Book returned! Rent fee ₹{rent_fee}")
    return redirect('transactions')

# --------- Delete book from existing book --------
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        book.delete()
        messages.success(request, "Book deleted successfully!")
        return redirect('books')
    return redirect('books')

# ---------------- IMPORT BOOKS ----------------
def import_books(request):
    if request.method == 'POST':
        num_books = int(request.POST.get('num_books', 0))
        title = request.POST.get('title', '').strip()
        page = 1
        imported = 0

        while imported < num_books:
            url = f'https://frappe.io/api/method/frappe-library?page={page}&title={title}'
            r = requests.get(url)
            if not r.ok:
                break
            data = r.json().get('message', [])
            if not data:
                break

            for b in data:
                if imported >= num_books:
                    break
                try:
                    Book.objects.create(
                        api_book_id=b.get('bookID'),
                        title=b.get('title', ''),
                        authors=b.get('authors', 'Unknown'),
                        isbn=b.get('isbn', ''),
                        isbn13=b.get('isbn13', ''),
                        language_code=b.get('language_code', ''),
                        num_pages=int(b.get('num_pages', 0)),
                        publisher=b.get('publisher', ''),
                        stock=1,
                        average_rating=float(b.get('average_rating', 0.0)) if b.get('average_rating') else None,
                        ratings_count=int(b.get('ratings_count', 0)) if b.get('ratings_count') else None,
                        text_reviews_count=int(b.get('text_reviews_count', 0)) if b.get('text_reviews_count') else None,
                        publication_date=(datetime.strptime(b.get('publication_date', ''), '%m/%d/%Y').date() if b.get('publication_date') else None)
                    )
                except Exception as e:
                    # optionally log error
                    continue
                imported += 1
            page += 1

        messages.success(request, f"Imported {imported} books successfully!")
        return redirect('books')

    return render(request, 'library_app/import_books.html')
