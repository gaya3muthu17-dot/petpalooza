from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Product, Category, VetSpeciality


def get_cart_count(request):
    if request.user.is_authenticated:
        from cart.models import CartItem
        return CartItem.objects.filter(user=request.user).count()
    return 0


def track_order(request):
    return render(request, 'track_order.html', {
        'cart_count': get_cart_count(request)
    })


def return_order(request):
    return render(request, 'return_order.html', {
        'cart_count': get_cart_count(request)
    })


def category_products(request, slug):
    try:
        category = Category.objects.get(slug=slug)
        products = Product.objects.filter(category=category)

        # Filters
        brand = request.GET.getlist('brand')
        size = request.GET.getlist('size')
        flavor = request.GET.getlist('flavor')

        if brand:
            products = products.filter(brand__in=brand)
        if size:
            products = products.filter(weight__in=size)
        if flavor:
            products = products.filter(flavor__in=flavor)

        # Sort
        sort = request.GET.get('sort', '')
        if sort == 'price_low':
            products = products.order_by('price')
        elif sort == 'price_high':
            products = products.order_by('-price')
        elif sort == 'new':
            products = products.order_by('-id')
        else:
            products = products.order_by('id')

    except Category.DoesNotExist:
        category = None
        products = []
        sort = ''

    return render(request, 'category.html', {
        'category': category,
        'products': products,
        'cart_count': get_cart_count(request),
        'current_sort': sort,
    })


def home(request):
    return render(request, 'home.html', {'cart_count': get_cart_count(request)})


def about(request):
    return render(request, 'about.html', {'cart_count': get_cart_count(request)})


def contact(request):
    return render(request, 'contact.html', {'cart_count': get_cart_count(request)})


def search(request):
    query = request.GET.get('q', '')
    products = []
    if query:
        from .models import Product
        products = Product.objects.filter(name__icontains=query)
    return render(request, 'search_results.html', {
        'products': products,
        'query': query,
        'cart_count': get_cart_count(request)
    })


def shop(request):
    products = Product.objects.all()
    return render(request, "shop.html", {"products": products})


def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            messages.error(request, 'No account found with this email')
            return render(request, 'login.html')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Incorrect password')
    return render(request, 'login.html', {'cart_count': get_cart_count(request)})


def signup(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists')
            return render(request, 'login.html')

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()
        login(request, user)
        messages.success(request, f'Account created! Welcome, {first_name}!')
        return redirect('home')

    return redirect('login')


def logout_view(request):
    logout(request)
    return redirect('home')


def product_detail(request, pk):
    product = Product.objects.get(pk=pk)
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(pk=pk)[:4]
    return render(request, 'product_detail.html', {
        'product': product,
        'related_products': related_products,
        'cart_count': get_cart_count(request)
    })


def pet_service(request):
    return render(request, 'pet_service.html', {
        'cart_count': get_cart_count(request)
    })


def consult_vet(request):
    specialities = VetSpeciality.objects.all()
    return render(request, 'consult_vet.html', {
        'specialities': specialities,
        'cart_count': get_cart_count(request)
    })


def consult_doctor(request):
    try:
        category, _ = Category.objects.get_or_create(
            name='Vet Consultation',
            slug='vet-consultation'
        )
        product, _ = Product.objects.get_or_create(
            name='Vet Consultation',
            defaults={
                'category': category,
                'price': 299,
                'description': 'Instant online vet consultation',
            }
        )
    except Exception as e:
        product = None

    return render(request, 'consult_doctor.html', {
        'product': product,
        'cart_count': get_cart_count(request)
    })