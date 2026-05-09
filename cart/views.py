from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import CartItem
from store.models import Product
import razorpay
import random
import string


@login_required(login_url='/login/')
def add_to_cart(request, pk):
    product = Product.objects.get(pk=pk)
    item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product
    )
    if not created:
        item.quantity += 1
        item.save()
    return redirect('cart_view')


@login_required(login_url='/login/')
def cart_view(request):
    items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.subtotal() for item in items)
    shipping = 99
    total = subtotal + shipping
    cart_count = items.count()
    return render(request, 'cart.html', {
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'cart_count': cart_count
    })


@login_required(login_url='/login/')
def remove_from_cart(request, pk):
    CartItem.objects.filter(user=request.user, id=pk).delete()
    return redirect('cart_view')


@login_required(login_url='/login/')
def update_quantity(request, pk, action):
    try:
        item = CartItem.objects.get(user=request.user, id=pk)
        if action == 'increase':
            item.quantity += 1
            item.save()
        elif action == 'decrease':
            if item.quantity > 1:
                item.quantity -= 1
                item.save()
            else:
                item.delete()
    except CartItem.DoesNotExist:
        pass
    return redirect('cart_view')


@login_required(login_url='/login/')
def checkout(request):
    items = CartItem.objects.filter(user=request.user)
    if not items:
        return redirect('cart_view')
    subtotal = sum(item.subtotal() for item in items)
    shipping = 99
    total = subtotal + shipping

    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )
    razorpay_order = client.order.create({
        'amount': int(total) * 100,
        'currency': 'INR',
        'payment_capture': 1
    })

    return render(request, 'checkout.html', {
        'items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'razorpay_order_id': razorpay_order['id'],
        'razorpay_key': settings.RAZORPAY_KEY_ID,
        'amount': int(total) * 100,
        'cart_count': items.count()
    })


@csrf_exempt
def payment_success(request):
    if request.method == 'POST':
        payment_id = request.POST.get('razorpay_payment_id', '')
        order_id = request.POST.get('razorpay_order_id', '')
        signature = request.POST.get('razorpay_signature', '')

        # Collect address details
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        address = request.POST.get('address', '')
        city = request.POST.get('city', '')
        state = request.POST.get('state', '')
        pincode = request.POST.get('pincode', '')
        phone = request.POST.get('phone', '')
        total = request.POST.get('total', '')

        context = {
            'total': total,
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'address': address,
            'city': city,
            'state': state,
            'pincode': pincode,
            'phone': phone,
        }

        # COD — skip Razorpay verification
        if order_id == 'COD_ORDER':
            if request.user.is_authenticated:
                CartItem.objects.filter(user=request.user).delete()
            context['payment_id'] = 'Cash on Delivery'
            return render(request, 'payment_success.html', context)

        # Online — verify Razorpay signature
        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
        try:
            client.utility.verify_payment_signature({
                'razorpay_payment_id': payment_id,
                'razorpay_order_id': order_id,
                'razorpay_signature': signature
            })
            if request.user.is_authenticated:
                CartItem.objects.filter(user=request.user).delete()
            context['payment_id'] = payment_id
            return render(request, 'payment_success.html', context)

        except Exception:
            return render(request, 'payment_failed.html')

    return redirect('home')