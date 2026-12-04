from uuid import uuid4

from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .forms import OrderForm
from .models import Order, OrderItem, Product


@require_safe
def catalog(request):
    products = Product.objects.filter(is_active=True)
    return render(request, "bakery/catalog.html", {"products": products})


@require_http_methods(["GET", "HEAD", "POST"])
def place_order(request):
    products = list(Product.objects.filter(is_active=True))
    form = OrderForm(
        products,
        request.POST if request.method == "POST" else None,
        initial={"submission_id": uuid4()},
    )
    if request.method == "POST" and form.is_valid():
        order_id = form.cleaned_data["submission_id"]
        try:
            with transaction.atomic():
                order = Order.objects.create(
                    id=order_id,
                    customer_name=form.cleaned_data["customer_name"],
                    customer_phone=form.cleaned_data["customer_phone"],
                    pickup_at=form.cleaned_data["pickup_at"],
                )
                OrderItem.objects.bulk_create(
                    [
                        OrderItem(
                            order=order,
                            product=product,
                            quantity=quantity,
                            unit_price=product.price,
                        )
                        for product, quantity in form.selected_products
                    ]
                )
        except IntegrityError:
            if not Order.objects.filter(pk=order_id).exists():
                raise
        return redirect("bakery:confirmation", order_id=order_id)
    return render(request, "bakery/order.html", {"form": form, "products": products})


@never_cache
@require_safe
def confirmation(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related("items__product"), pk=order_id)
    return render(request, "bakery/confirmation.html", {"order": order})
