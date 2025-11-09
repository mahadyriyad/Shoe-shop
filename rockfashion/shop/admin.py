
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import (
    User, Category, Product, ProductSize, ProductColor,
    Wishlist, Cart, CartItem, Order, OrderItem, PromoCode, Review
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'is_verified', 'is_staff']
    list_filter = ['is_staff', 'is_verified', 'is_active']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('phone', 'address', 'is_verified', 'verification_code')}),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category_type', 'icon', 'product_count', 'is_active', 'created_at']
    list_filter = ['category_type', 'is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 1


class ProductColorInline(admin.TabularInline):
    model = ProductColor
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'gender', 'price_display', 'stock_display', 
                    'rating', 'is_featured', 'is_bestseller', 'is_active']
    list_filter = ['category', 'gender', 'is_active', 'is_featured', 'is_bestseller', 'created_at']
    search_fields = ['name', 'description', 'sku']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_featured', 'is_bestseller', 'is_active']
    inlines = [ProductSizeInline, ProductColorInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'category', 'gender')
        }),
        ('Pricing', {
            'fields': ('price', 'discount_price', 'discount_percentage')
        }),
        ('Media', {
            'fields': ('image', 'image_url')
        }),
        ('Inventory', {
            'fields': ('stock_quantity', 'sku')
        }),
        ('Rating & Reviews', {
            'fields': ('rating', 'review_count')
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured', 'is_bestseller')
        }),
    )
    
    def price_display(self, obj):
        if obj.discount_price:
            return format_html(
                '<span style="color: green;">৳{}</span> <del>৳{}</del>',
                obj.discount_price, obj.price
            )
        return f'৳{obj.price}'
    price_display.short_description = 'Price'
    
    def stock_display(self, obj):
        status = obj.get_stock_status()
        colors = {'high': 'green', 'low': 'orange', 'out': 'red'}
        return format_html(
            '<span style="color: {};">{} units</span>',
            colors.get(status, 'black'), obj.stock_quantity
        )
    stock_display.short_description = 'Stock'


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'product__name']


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'size', 'color', 'get_total']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user_display', 'item_count', 'total_amount', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'session_key']
    inlines = [CartItemInline]
    
    def user_display(self, obj):
        return obj.user.email if obj.user else f'Guest ({obj.session_key[:8]}...)'
    user_display.short_description = 'User'
    
    def item_count(self, obj):
        return obj.get_item_count()
    item_count.short_description = 'Items'
    
    def total_amount(self, obj):
        return f'৳{obj.get_total()}'
    total_amount.short_description = 'Total'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price', 'size', 'color', 'get_total']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'full_name', 'total', 'payment_method', 
                    'status', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['order_number', 'user__email', 'full_name', 'email', 'phone']
    list_editable = ['status']
    inlines = [OrderItemInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'status')
        }),
        ('Customer Details', {
            'fields': ('full_name', 'email', 'phone', 'address', 'city', 'postal_code')
        }),
        ('Payment', {
            'fields': ('payment_method', 'subtotal', 'discount', 'total', 'promo_code')
        }),
    )
    
    readonly_fields = ['order_number', 'created_at']


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_display', 'valid_from', 'valid_to', 
                    'usage_display', 'is_active']
    list_filter = ['is_active', 'valid_from', 'valid_to']
    search_fields = ['code']
    list_editable = ['is_active']
    
    def discount_display(self, obj):
        if obj.discount_amount:
            return f'৳{obj.discount_amount}'
        return f'{obj.discount_percentage}%'
    discount_display.short_description = 'Discount'
    
    def usage_display(self, obj):
        if obj.max_uses == 0:
            return f'{obj.times_used} / Unlimited'
        return f'{obj.times_used} / {obj.max_uses}'
    usage_display.short_description = 'Usage'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['product__name', 'user__email', 'comment']
    readonly_fields = ['created_at']