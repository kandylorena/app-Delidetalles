from django.views.generic import CreateView, ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.http import FileResponse
from pathlib import Path
from django.conf import settings
from .models import Order, OrderItem
from .forms import OrderForm
from .utils import save_receipt_file, save_whatsapp_notification


class CheckoutView(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = "orders/checkout.html"
    success_url = reverse_lazy("orders:order_list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        cart = getattr(self.request.user, "cart", None)
        if not cart or not cart.items.exists():
            return self.form_invalid(form)
        form.instance.total = cart.total()
        response = super().form_valid(form)
        for item in cart.items.all():
            OrderItem.objects.create(
                order=self.object,
                product=item.product,
                product_name=item.product.name,
                quantity=item.quantity,
                unit_price=item.product.price,
            )
        cart.items.all().delete()

        receipt_path = save_receipt_file(self.object)
        notif_path, whatsapp_number = save_whatsapp_notification(self.object)

        if whatsapp_number:
            messages.success(
                self.request,
                f"Pedido #{self.object.id} confirmado. "
                f"Recibirás la confirmación al {whatsapp_number}."
            )
        else:
            messages.success(
                self.request,
                f"Pedido #{self.object.id} confirmado. "
                f"Comprobante guardado."
            )

        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = getattr(self.request.user, "cart", None)
        context["cart"] = cart
        return context


class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "orders/order_list.html"
    context_object_name = "orders"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "orders/order_detail.html"
    context_object_name = "order"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


def receipt_download(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    filepath = Path(settings.MEDIA_ROOT) / "receipts" / f"pedido_{order.id}.txt"
    if not filepath.exists():
        save_receipt_file(order)
    return FileResponse(open(filepath, "rb"), as_attachment=True, filename=f"pedido_{order.id}.txt")
