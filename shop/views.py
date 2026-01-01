from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Category, Product, Cart, CartItem, OrderHistory, Wishlist
from .forms import UserRegistrationForm, UserLoginForm, CategoryForm, ProductForm
import json


# ============================================
# AUTHENTICATION VIEWS
# ============================================

def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created successfully.')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


# ============================================
# PRODUCT BROWSING VIEWS
# ============================================

def home_view(request):
    """Home page with categories and featured products"""
    categories = Category.objects.all()
    featured_products = Product.objects.filter(stock__gt=0)[:8]
    
    context = {
        'categories': categories,
        'featured_products': featured_products,
    }
    return render(request, 'home.html', context)


def product_list_view(request):
    """Product list with search and category filter"""
    products = Product.objects.all()
    categories = Category.objects.all()
    
    # Category filter
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # Search filter
    search_query = request.GET.get('search')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(products, 12)  # 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_id,
        'search_query': search_query,
    }
    return render(request, 'products/product_list.html', context)


def product_detail_view(request, product_id):
    """Product detail page"""
    product = get_object_or_404(Product, id=product_id)
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product_id)[:4]
    
    # Check if product is in user's wishlist
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(
            user=request.user, 
            product=product
        ).exists()
    
    context = {
        'product': product,
        'related_products': related_products,
        'in_wishlist': in_wishlist,
    }
    return render(request, 'products/product_detail.html', context)


# ============================================
# WISHLIST VIEWS
# ============================================

@login_required
def wishlist_view(request):
    """Display user's wishlist"""
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    
    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'wishlist/wishlist.html', context)


@login_required
def add_to_wishlist(request, product_id):
    """Add product to wishlist"""
    product = get_object_or_404(Product, id=product_id)
    
    # Check if already in wishlist
    wishlist_item, created = Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )
    
    if created:
        messages.success(request, f'{product.name} has been added to your wishlist.')
    else:
        messages.info(request, f'{product.name} is already in your wishlist.')
    
    # Redirect back to previous page
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


@login_required
def remove_from_wishlist(request, product_id):
    """Remove product from wishlist"""
    product = get_object_or_404(Product, id=product_id)
    
    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.success(request, f'{product.name} has been removed from your wishlist.')
    
    return redirect('wishlist')


# ============================================
# CART VIEWS
# ============================================

@login_required
def cart_view(request):
    """Display shopping cart"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': cart.get_total_price(),
    }
    return render(request, 'cart/cart.html', context)


@login_required
def add_to_cart(request, product_id):
    """Add product to cart"""
    product = get_object_or_404(Product, id=product_id)
    
    # Check stock availability
    if not product.is_in_stock():
        messages.error(request, f'{product.name} is currently out of stock.')
        return redirect(request.META.get('HTTP_REFERER', 'product_list'))
    
    # Get or create cart
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Check if product already in cart
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 1}
    )
    
    if created:
        messages.success(request, f'{product.name} has been added to your cart.')
    else:
        messages.info(request, f'{product.name} is already in your cart. You can update the quantity from the cart page.')
    
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


@login_required
def update_cart_quantity(request, cart_item_id):
    """Update cart item quantity"""
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
        new_quantity = int(request.POST.get('quantity', 1))
        
        # Validate stock
        if new_quantity > cart_item.product.stock:
            messages.error(request, f'Only {cart_item.product.stock} units of {cart_item.product.name} are available in stock.')
            return redirect('cart')
        
        if new_quantity <= 0:
            cart_item.delete()
            messages.success(request, 'Item removed from cart.')
        else:
            cart_item.quantity = new_quantity
            cart_item.save()
            messages.success(request, 'Cart updated successfully.')
    
    return redirect('cart')


@login_required
def remove_from_cart(request, cart_item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    
    messages.success(request, f'{product_name} has been removed from your cart.')
    return redirect('cart')


# ============================================
# CHECKOUT & ORDER VIEWS
# ============================================

@login_required
def checkout_view(request):
    """Checkout page"""
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': cart.get_total_price(),
    }
    return render(request, 'cart/checkout.html', context)


@login_required
def place_order(request):
    """Place order and process checkout"""
    if request.method != 'POST':
        return redirect('checkout')
    
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    
    # Validate stock for all items
    for item in cart_items:
        if item.quantity > item.product.stock:
            messages.error(request, f'Insufficient stock for {item.product.name}. Only {item.product.stock} units available.')
            return redirect('cart')
    
    # Create order items list
    order_items = []
    total_price = 0
    
    for item in cart_items:
        order_items.append({
            'product_id': item.product.id,
            'product_name': item.product.name,
            'quantity': item.quantity,
            'price': float(item.product.price),
            'subtotal': float(item.get_subtotal()),
        })
        total_price += item.get_subtotal()
        
        # Reduce stock
        item.product.stock -= item.quantity
        item.product.save()
    
    # Create order
    order = OrderHistory.objects.create(
        user=request.user,
        total_price=total_price,
        status='pending'
    )
    order.set_items(order_items)
    order.save()
    
    # Clear cart
    cart_items.delete()
    
    messages.success(request, 'Your order has been placed successfully!')
    return redirect('order_success', order_id=order.id)


@login_required
def order_success_view(request, order_id):
    """Order success confirmation page"""
    order = get_object_or_404(OrderHistory, id=order_id, user=request.user)
    
    context = {
        'order': order,
        'order_items': order.get_items(),
    }
    return render(request, 'orders/order_success.html', context)


@login_required
def order_history_view(request):
    """Display user's order history"""
    orders = OrderHistory.objects.filter(user=request.user)
    
    # Pagination
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'orders/order_history.html', context)


# ============================================
# ADMIN VIEWS - CATEGORY MANAGEMENT
# ============================================

def is_staff_user(user):
    """Check if user is staff"""
    return user.is_staff


@user_passes_test(is_staff_user)
def admin_category_list(request):
    """Admin: List all categories"""
    categories = Category.objects.all()
    
    context = {
        'categories': categories,
    }
    return render(request, 'admin/category_list.html', context)


@user_passes_test(is_staff_user)
def admin_category_create(request):
    """Admin: Create new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Category "{category.name}" has been created successfully.')
            return redirect('admin_category_list')
    else:
        form = CategoryForm()
    
    context = {
        'form': form,
        'action': 'Create',
    }
    return render(request, 'admin/category_form.html', context)


@user_passes_test(is_staff_user)
def admin_category_update(request, category_id):
    """Admin: Update category"""
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Category "{category.name}" has been updated successfully.')
            return redirect('admin_category_list')
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'form': form,
        'category': category,
        'action': 'Update',
    }
    return render(request, 'admin/category_form.html', context)


@user_passes_test(is_staff_user)
def admin_category_delete(request, category_id):
    """Admin: Delete category"""
    category = get_object_or_404(Category, id=category_id)
    category_name = category.name
    category.delete()
    
    messages.success(request, f'Category "{category_name}" has been deleted successfully.')
    return redirect('admin_category_list')


# ============================================
# ADMIN VIEWS - PRODUCT MANAGEMENT
# ============================================

@user_passes_test(is_staff_user)
def admin_product_list(request):
    """Admin: List all products"""
    products = Product.objects.select_related('category').all()
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'admin/product_list.html', context)


@user_passes_test(is_staff_user)
def admin_product_create(request):
    """Admin: Create new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" has been created successfully.')
            return redirect('admin_product_list')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'action': 'Create',
    }
    return render(request, 'admin/product_form.html', context)


@user_passes_test(is_staff_user)
def admin_product_update(request, product_id):
    """Admin: Update product"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" has been updated successfully.')
            return redirect('admin_product_list')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'action': 'Update',
    }
    return render(request, 'admin/product_form.html', context)


@user_passes_test(is_staff_user)
def admin_product_delete(request, product_id):
    """Admin: Delete product"""
    product = get_object_or_404(Product, id=product_id)
    product_name = product.name
    product.delete()
    
    messages.success(request, f'Product "{product_name}" has been deleted successfully.')
    return redirect('admin_product_list')


# ============================================
# ADMIN VIEWS - ORDER MANAGEMENT
# ============================================

@user_passes_test(is_staff_user)
def admin_order_list(request):
    """Admin: View all orders"""
    orders = OrderHistory.objects.select_related('user').all()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    # Pagination
    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_choices': OrderHistory.STATUS_CHOICES,
        'selected_status': status,
    }
    return render(request, 'admin/order_list.html', context)
