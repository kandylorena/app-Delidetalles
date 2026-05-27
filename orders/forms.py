from django import forms
from django.utils import timezone
from datetime import timedelta
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["address", "delivery_date", "notes"]
        widgets = {
            "address": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Ej: Av. Siempre Viva 123, Santiago",
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300 resize-none",
                }
            ),
            "delivery_date": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300",
                }
            ),
            "notes": forms.Textarea(
                attrs={
                    "rows": 2,
                    "placeholder": "Ej: Prefiero que sea antes de las 12:00",
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-300 resize-none",
                }
            ),
        }
        labels = {
            "address": "Dirección de entrega",
            "delivery_date": "Fecha de entrega",
            "notes": "Notas adicionales (opcional)",
        }
        help_texts = {
            "address": "Indica la dirección donde quieres recibir tu pedido.",
            "delivery_date": "Selecciona el día en que necesitas el pedido (mínimo 2 días a partir de hoy).",
            "notes": "Cualquier indicación especial para tu pedido.",
        }

    def clean_delivery_date(self):
        date = self.cleaned_data["delivery_date"]
        min_date = timezone.localdate() + timedelta(days=2)
        if date < min_date:
            raise forms.ValidationError(
                f"La fecha de entrega debe ser al menos 2 días después de hoy (mínimo {min_date.strftime('%d/%m/%Y')})."
            )
        return date
