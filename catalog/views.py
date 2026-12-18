from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from .models import Book
from .forms import BookForm


def book_list(request):
    q = request.GET.get('q')
    books = Book.objects.all()
    year = request.GET.get('year')

    if q:
        books = books.filter(title__icontains=q)
    if year:
        books = books.filter(year=year)

    paginator = Paginator(books, 5)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'catalog/book_list.html',
        {'page_obj': page_obj, 'q': q, 'year': year}
    )


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'catalog/book_detail.html', {'book': book})


@login_required
def book_create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.created_by = request.user
            book.save()
            return redirect('book_list')
    else:
        form = BookForm()
    return render(
        request,
        'catalog/book_form.html',
        {'form': form, 'is_edit': False}
    )


@login_required
def book_edit(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.created_by != request.user and not request.user.is_superuser:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('book_list')
    else:
        form = BookForm(instance=book)
    return render(
        request,
        'catalog/book_form.html',
        {'form': form, 'is_edit': True}
    )


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.created_by != request.user and not request.user.is_superuser:
        return HttpResponseForbidden()
    if request.method == 'POST':
        book.delete()
        return redirect('book_list')
    else:
        return render(
            request,
            'catalog/book_confirm_delete.html',
            {'book': book}
        )


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # сразу войти после регистрации
            return redirect('book_list')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})
