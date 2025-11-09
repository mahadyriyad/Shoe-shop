from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.http import require_POST
from django.db.models import Q, Avg
from .models import (
    User, Product, Category, Cart, CartItem, 
    Wishlist, Order, OrderItem, PromoCode, Review
)
from .forms import UserCreationForm, LoginForm
import json


def index(request):
    """Home page view"""
    categories = Category.objects.filter(is_active=True)
    featured_products = Product.objects.filter(is_active=True, is_featured=True)[:6]
    bestsellers = Product.objects.filter(is_active=True, is_bestseller=True)[:6]
    
    men_products = Product.objects.filter(is_active=True, gender='M')[:8]
    women_products = Product.objects.filter(is_active=True, gender='F')[:8]
    kids_products = Product.objects.filter(is_active=True, gender='K')[:4]
    elderly_products = Product.objects.filter(is_active=True, gender='E')[:4]
    
    all_products = Product.objects.filter(is_active=True)[:12]
    
    context = {
        'categories': categories,
        'featured_products': featured_products,
        'bestsellers': bestsellers,
        'men_products': men_products,
        'women_products': women_products,
        'kids_products': kids_products,
        'elderly_products': elderly_products,
        'all_products': all_products,
    }
    return render(request, 'index.html', context)


def product_list(request):
    """Product listing with filters"""
    products = Product.objects.filter(is_active=True)
    
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    gender = request.GET.get('gender')
    if gender:
        products = products.filter(gender=gender)
    
    search = request.GET.get('search')
    if search:
        products = products.filter(
            Q(name__icontains=search) | 
            Q(description__icontains=search)
        )
    
    sort = request.GET.get('sort', 'newest')
    if sort == 'price-low':
        products = products.order_by('price')
    elif sort == 'price-high':
        products = products.order_by('-price')
    elif sort == 'rating':
        products = products.order_by('-rating')
    else:
        products = products.order_by('-created_at')
    
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    """Product detail view"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id)[:4]
    
    reviews = product.reviews.all()[:10]
    
    context = {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
    }
    return render(request, 'products/product_detail.html', context)


@require_POST
def add_to_cart(request):
    """Add product to cart (AJAX)"""
    try:
        data = json.loads(request.body)
        product_slug = data.get('product_slug')
        quantity = int(data.get('quantity', 1))
        size = data.get('size', '')
        color = data.get('color', '')
        
        product = get_object_or_404(Product, slug=product_slug)
        
        if product.stock_quantity < quantity:
            return JsonResponse({
                'success': False,
                'message': 'Not enough stock available'
            })
        
        if request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=request.user)
        else:
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            cart, created = Cart.objects.get_or_create(session_key=session_key)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            size=size,
            color=color,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            if cart_item.quantity > product.stock_quantity:
                return JsonResponse({
                    'success': False,
                    'message': 'Not enough stock available'
                })
            cart_item.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Product added to cart',
            'cart_count': cart.get_item_count()
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


@login_required
@require_POST
def add_to_wishlist(request):
    """Add product to wishlist (AJAX)"""
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        product = get_object_or_404(Product, id=product_id)
        
        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )
        
        if created:
            return JsonResponse({
                'success': True,
                'message': 'Added to wishlist',
                'action': 'added'
            })
        else:
            wishlist_item.delete()
            return JsonResponse({
                'success': True,
                'message': 'Removed from wishlist',
                'action': 'removed'
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


def cart_view(request):
    """View cart"""
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        session_key = request.session.session_key
        cart = Cart.objects.filter(session_key=session_key).first() if session_key else None
    
    context = {
        'cart': cart,
    }
    return render(request, 'cart/cart.html', context)


@require_POST
def update_cart(request):
    """Update cart item quantity (AJAX)"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = int(data.get('quantity'))
        
        cart_item = get_object_or_404(CartItem, id=item_id)
        
        if quantity <= 0:
            cart_item.delete()
        else:
            if quantity > cart_item.product.stock_quantity:
                return JsonResponse({
                    'success': False,
                    'message': 'Not enough stock available'
                })
            cart_item.quantity = quantity
            cart_item.save()
        
        return JsonResponse({
            'success': True,
            'cart_total': float(cart_item.cart.get_total()),
            'item_total': float(cart_item.get_total()) if quantity > 0 else 0
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


def remove_from_cart(request, item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    messages.success(request, 'Item removed from cart')
    return redirect('cart')


@require_POST
def apply_promo(request):
    """Apply promo code (AJAX)"""
    try:
        data = json.loads(request.body)
        code = data.get('code')
        cart_total = float(data.get('total', 0))
        
        promo = PromoCode.objects.filter(code=code).first()
        
        if not promo:
            return JsonResponse({
                'success': False,
                'message': 'Invalid promo code'
            })
        
        if not promo.is_valid():
            return JsonResponse({
                'success': False,
                'message': 'Promo code has expired or reached maximum uses'
            })
        
        if promo.discount_amount:
            discount = float(promo.discount_amount)
        else:
            discount = (cart_total * promo.discount_percentage) / 100
        
        return JsonResponse({
            'success': True,
            'message': f'Promo code applied! You saved ৳{discount:.2f}',
            'discount': discount,
            'code': code
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        })


@login_required
def checkout(request):
    """Checkout page"""
    cart = Cart.objects.filter(user=request.user).first()
    
    if not cart or cart.get_item_count() == 0:
        messages.warning(request, 'Your cart is empty')
        return redirect('cart')
    
    if request.method == 'POST':
        order = Order.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            email=request.POST.get('email'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            postal_code=request.POST.get('postal_code'),
            payment_method=request.POST.get('payment_method'),
            subtotal=cart.get_total(),
            total=cart.get_total(),
            promo_code=request.POST.get('promo_code', '')
        )
        
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.get_display_price(),
                size=item.size,
                color=item.color
            )
            item.product.stock_quantity -= item.quantity
            item.product.save()
        
        cart.items.all().delete()
        
        messages.success(request, f'Order placed successfully! Order number: {order.order_number}')
        return redirect('order_success', order_number=order.order_number)
    
    context = {
        'cart': cart,
    }
    return render(request, 'cart/checkout.html', context)


@login_required
def order_success(request, order_number):
    """Order success page"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    context = {
        'order': order,
    }
    return render(request, 'orders/order_success.html', context)


@login_required
def order_list(request):
    """User's order list"""
    orders = Order.objects.filter(user=request.user)
    context = {
        'orders': orders,
    }
    return render(request, 'orders/order_list.html', context)


@login_required
def order_detail(request, order_number):
    """Order detail view"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    context = {
        'order': order,
    }
    return render(request, 'orders/order_detail.html', context)


def register(request):
    """User registration with email verification"""
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_verified = False  # Or True if you don't need verification
            user.save()
            
            code = user.generate_verification_code()
            try:
                send_mail(
                    'Verify Your Email - RockFashion',
                    f'Your verification code is: {code}',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
                messages.success(request, 'Registration successful! Please check your email for a verification code.')
            except Exception:
                messages.warning(request, f'Registration successful, but could not send email. Your verification code is: {code}')
            return redirect('verify_email', user_id=user.id)
    else:
        form = UserCreationForm()
    return render(request, 'auth/register.html', {'form': form})


def verify_email(request, user_id):
    """Email verification"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        code = request.POST.get('code')
        
        if code == user.verification_code:
            user.is_verified = True
            user.verification_code = ''
            user.save()
            login(request, user)
            messages.success(request, 'Email verified successfully!')
            return redirect('index')
        else:
            messages.error(request, 'Invalid verification code')
    
    context = {
        'user': user,
    }
    return render(request, 'auth/verify_email.html', context)


@require_POST
def resend_verification(request, user_id):
    """Resend verification code"""
    user = get_object_or_404(User, id=user_id)
    code = user.generate_verification_code()
    
    try:
        send_mail(
            'Verify Your Email - RockFashion',
            f'Your verification code is: {code}',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return JsonResponse({
            'success': True,
            'message': 'Verification code sent!'
        })
    except Exception as e:
        return JsonResponse({
            'success': True,
            'message': f'Your verification code is: {code}'
        })


def user_login(request):
    """User login"""
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_verified:
                messages.warning(request, 'Please verify your email first.')
                return redirect('verify_email', user_id=user.id)

            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')

            # Merge guest cart with user cart
            session_key = request.session.get_session_key()
            if session_key:
                try:
                    guest_cart = Cart.objects.get(session_key=session_key)
                    user_cart, created = Cart.objects.get_or_create(user=user)
                    for item in guest_cart.items.all():
                        # Move item to user's cart
                        item.cart = user_cart
                        item.save()
                    guest_cart.delete()
                except Cart.DoesNotExist:
                    pass

            next_url = request.GET.get('next')
            return redirect(next_url or 'index')
    else:
        form = LoginForm()
    return render(request, 'auth/login.html', {'form': form})


@login_required
def user_logout(request):
    """User logout"""
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('index')


@login_required
def profile(request):
    """User profile"""
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.phone = request.POST.get('phone')
        request.user.address = request.POST.get('address')
        request.user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    context = {
        'orders': Order.objects.filter(user=request.user)[:5],
    }
    return render(request, 'auth/profile.html', context)


@login_required
def wishlist_view(request):
    """View wishlist"""
    wishlist_items = Wishlist.objects.filter(user=request.user)
    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'wishlist/wishlist.html', context)


@login_required
@require_POST
def add_review(request, slug):
    """Add product review"""
    try:
        product = get_object_or_404(Product, slug=slug)
        rating = int(request.POST.get('rating'))
        comment = request.POST.get('comment')
        
        review, created = Review.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={
                'rating': rating,
                'comment': comment
            }
        )
        
        avg_rating = product.reviews.aggregate(Avg('rating'))['rating__avg']
        product.rating = avg_rating or 0
        product.review_count = product.reviews.count()
        product.save()
        
        messages.success(request, 'Review added successfully!')
        return redirect('product_detail', slug=slug)
        
    except Exception as e:
        messages.error(request, 'Error adding review')
        return redirect('product_detail', slug=slug)


def search(request):
    """Search products"""
    query = request.GET.get('q', '')
    products = Product.objects.filter(
        Q(name__icontains=query) | 
        Q(description__icontains=query),
        is_active=True
    )
    
    context = {
        'products': products,
        'query': query,
    }
    return render(request, 'products/search_results.html', context)