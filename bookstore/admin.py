from django.contrib import admin
from django.utils.html import format_html
from .models import Book, Category, Subscriber, Cart, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'book_count']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Books'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['book', 'quantity', 'price', 'subtotal']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'price', 'stock', 'rating',
                    'is_best_seller', 'is_new_arrival', 'is_featured', 'cover_preview']
    list_filter = ['category', 'is_best_seller', 'is_new_arrival', 'is_featured', 'is_audiobook', 'language']
    search_fields = ['title', 'author', 'isbn']
    list_editable = ['price', 'stock', 'is_best_seller', 'is_new_arrival', 'is_featured']
    fieldsets = (
        ('Basic Info', {'fields': ('title', 'author', 'category', 'description', 'isbn')}),
        ('Pricing & Stock', {'fields': ('price', 'stock')}),
        ('Book Details', {'fields': ('pages', 'language', 'published_date', 'rating')}),
        ('Cover Image', {'fields': ('cover_image', 'cover_url')}),
        ('Featured Sections', {'fields': ('is_best_seller', 'is_new_arrival', 'is_featured', 'is_audiobook')}),
    )

    def cover_preview(self, obj):
        url = obj.get_cover()
        if url:
            return format_html('<img src="{}" style="height:50px;border-radius:4px;">', url)
        return '—'
    cover_preview.short_description = 'Cover'


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ['email', 'subscribed_at', 'is_active']
    list_filter = ['is_active']
    search_fields = ['email']
    readonly_fields = ['subscribed_at']
    actions = ['mark_inactive']

    def mark_inactive(self, request, queryset):
        queryset.update(is_active=False)
    mark_inactive.short_description = 'Mark selected as inactive'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'full_name', 'email', 'total_amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'full_name', 'email']
    readonly_fields = ['order_number', 'session_key', 'created_at']
    inlines = [OrderItemInline]
    list_editable = ['status']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['session_key', 'book', 'quantity', 'added_at']
    search_fields = ['book__title']


# Customize admin site header
admin.site.site_header = '📚 BookStore Admin'
admin.site.site_title = 'BookStore Admin Panel'
admin.site.index_title = 'Welcome to BookStore Management'
