from .models import Cart, Wishlist, Category

def cart_count(request):
    """Add cart and wishlist count to all templates"""
    cart_count = 0
    wishlist_count = 0
    cart = None
    
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        wishlist_count = Wishlist.objects.filter(user=request.user).count()
    else:
        session_key = request.session.session_key
        if session_key:
            cart = Cart.objects.filter(session_key=session_key).first()
    
    if cart:
        cart_count = cart.get_item_count()
    
    # Get categories for navigation
    categories = Category.objects.filter(is_active=True)
    
    return {
        'cart_count': cart_count,
        'wishlist_count': wishlist_count,
        'cart': cart,
        'nav_categories': categories,
    }
