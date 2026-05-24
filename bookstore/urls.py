from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('categories/', views.category_list, name='categories'),
    path('best-sellers/', views.best_sellers, name='best_sellers'),
    path('new-arrivals/', views.new_arrivals, name='new_arrivals'),
    path('audiobooks/', views.audiobooks, name='audiobooks'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:pk>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<str:order_number>/', views.order_success, name='order_success'),
    path('subscribe/', views.subscribe, name='subscribe'),
    path('about/', views.about, name='about'),
]
