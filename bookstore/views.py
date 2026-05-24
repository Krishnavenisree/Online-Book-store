import json
import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from django.db.models import Q
from .models import Book, Category, Subscriber, Cart, Order, OrderItem


def get_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


# ─── HOME ────────────────────────────────────────────────────────────────────
def home(request):
    featured_books = Book.objects.filter(is_featured=True)[:8]
    best_sellers = Book.objects.filter(is_best_seller=True)[:8]
    new_arrivals = Book.objects.filter(is_new_arrival=True)[:8]
    categories = Category.objects.all()
    audiobooks = Book.objects.filter(is_audiobook=True)[:4]
    context = {
        'featured_books': featured_books,
        'best_sellers': best_sellers,
        'new_arrivals': new_arrivals,
        'categories': categories,
        'audiobooks': audiobooks,
    }
    return render(request, 'bookstore/home.html', context)


# ─── BOOK LIST ────────────────────────────────────────────────────────────────
def book_list(request):
    books = Book.objects.all()
    categories = Category.objects.all()
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', '-created_at')

    if category_slug:
        books = books.filter(category__slug=category_slug)
    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) |
            Q(author__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    valid_sorts = ['price', '-price', 'title', '-title', 'rating', '-rating', '-created_at']
    if sort_by in valid_sorts:
        books = books.order_by(sort_by)

    context = {
        'books': books,
        'categories': categories,
        'active_category': category_slug,
        'search_query': search_query,
        'sort_by': sort_by,
        'total_count': books.count(),
    }
    return render(request, 'bookstore/book_list.html', context)


# ─── BOOK DETAIL ─────────────────────────────────────────────────────────────
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    related_books = Book.objects.filter(category=book.category).exclude(pk=pk)[:4]
    ai_summary = None
    summary_error = None

    api_key = getattr(settings, 'GEMINI_API_KEY', '')
    if api_key and api_key != 'YOUR_GEMINI_API_KEY_HERE':
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}"
            payload = {
                "contents": [{
                    "parts": [{
                        "text": f"Give a brief 3-4 sentence summary of the book '{book.title}' by {book.author}. Keep it engaging and spoiler-free."
                    }]
                }]
            }
            response = requests.post(url, json=payload, timeout=10)
            data = response.json()
            if 'candidates' in data:
                ai_summary = data['candidates'][0]['content']['parts'][0]['text']
            else:
                summary_error = "AI summary unavailable at the moment."
        except Exception:
            summary_error = "Could not fetch AI summary right now."
    else:
        summary_error = "Add your Gemini API key in settings.py to enable AI summaries."

    context = {
        'book': book,
        'related_books': related_books,
        'ai_summary': ai_summary,
        'summary_error': summary_error,
        'stars': book.get_stars(),
    }
    return render(request, 'bookstore/book_detail.html', context)


# ─── CATEGORIES ──────────────────────────────────────────────────────────────
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'bookstore/categories.html', {'categories': categories})


# ─── CART ────────────────────────────────────────────────────────────────────
def cart_view(request):
    session_key = get_session_key(request)
    cart_items = Cart.objects.filter(session_key=session_key).select_related('book')
    total = sum(item.subtotal() for item in cart_items)
    return render(request, 'bookstore/cart.html', {'cart_items': cart_items, 'total': total})


def add_to_cart(request, pk):
    book = get_object_or_404(Book, pk=pk)
    session_key = get_session_key(request)
    cart_item, created = Cart.objects.get_or_create(session_key=session_key, book=book)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'"{book.title}" added to cart!')
    return redirect(request.META.get('HTTP_REFERER', 'home'))


def remove_from_cart(request, pk):
    session_key = get_session_key(request)
    Cart.objects.filter(session_key=session_key, book_id=pk).delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


def update_cart(request, pk):
    session_key = get_session_key(request)
    quantity = int(request.POST.get('quantity', 1))
    if quantity > 0:
        Cart.objects.filter(session_key=session_key, book_id=pk).update(quantity=quantity)
    else:
        Cart.objects.filter(session_key=session_key, book_id=pk).delete()
    return redirect('cart')


# ─── CHECKOUT ────────────────────────────────────────────────────────────────
def checkout(request):
    session_key = get_session_key(request)
    cart_items = Cart.objects.filter(session_key=session_key).select_related('book')
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart')
    total = sum(item.subtotal() for item in cart_items)

    if request.method == 'POST':
        order = Order.objects.create(
            session_key=session_key,
            full_name=request.POST.get('full_name'),
            email=request.POST.get('email'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            pincode=request.POST.get('pincode'),
            phone=request.POST.get('phone'),
            total_amount=total,
        )
        for item in cart_items:
            OrderItem.objects.create(
                order=order, book=item.book,
                quantity=item.quantity, price=item.book.price
            )
        cart_items.delete()
        return redirect('order_success', order_number=order.order_number)

    return render(request, 'bookstore/checkout.html', {'cart_items': cart_items, 'total': total})


def order_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'bookstore/order_success.html', {'order': order})


# ─── NEWSLETTER ──────────────────────────────────────────────────────────────
def subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            obj, created = Subscriber.objects.get_or_create(email=email)
            if created:
                messages.success(request, '🎉 Thank you for subscribing!')
            else:
                messages.info(request, 'You are already subscribed!')
        else:
            messages.error(request, 'Please enter a valid email.')
    return redirect(request.META.get('HTTP_REFERER', 'home'))


# ─── SPECIAL SECTIONS ────────────────────────────────────────────────────────
def best_sellers(request):
    books = Book.objects.filter(is_best_seller=True)
    return render(request, 'bookstore/book_list.html', {
        'books': books, 'page_title': '⭐ Best Sellers',
        'categories': Category.objects.all(),
    })


def new_arrivals(request):
    books = Book.objects.filter(is_new_arrival=True)
    return render(request, 'bookstore/book_list.html', {
        'books': books, 'page_title': '🆕 New Arrivals',
        'categories': Category.objects.all(),
    })


def audiobooks(request):
    books = Book.objects.filter(is_audiobook=True)
    return render(request, 'bookstore/book_list.html', {
        'books': books, 'page_title': '🎧 Audiobooks',
        'categories': Category.objects.all(),
    })


# ─── ABOUT / CONTACT ─────────────────────────────────────────────────────────
def about(request):
    return render(request, 'bookstore/about.html')
