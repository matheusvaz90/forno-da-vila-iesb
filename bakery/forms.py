import re
from datetime import time, timedelta

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone


class OrderForm(forms.Form):
    submission_id = forms.UUIDField(widget=forms.HiddenInput)
    customer_name = forms.CharField(
        label="Nome", max_length=100, widget=forms.TextInput(attrs={"autocomplete": "name"})
    )
    customer_phone = forms.CharField(
        label="Telefone com DDD",
        max_length=20,
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel-national"}),
    )
    pickup_at = forms.DateTimeField(
        label="Data e hora da retirada",
        help_text="Escolha um horário entre 7h e 19h, com pelo menos 30 minutos de antecedência.",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}
        ),
    )

    def __init__(self, products, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.products = products
        for product in products:
            self.fields[f"quantity_{product.pk}"] = forms.IntegerField(
                label=product.name, min_value=0, max_value=99, required=False, initial=0
            )

    @property
    def product_fields(self):
        return [(product, self[f"quantity_{product.pk}"]) for product in self.products]

    @property
    def pickup_fields(self):
        return [self[name] for name in ("customer_name", "customer_phone", "pickup_at")]

    @property
    def selected_products(self):
        return [
            (product, self.cleaned_data[field.name])
            for product, field in self.product_fields
            if self.cleaned_data.get(field.name)
        ]

    def clean_customer_phone(self):
        phone = self.cleaned_data["customer_phone"]
        digits = re.sub(r"[^0-9]", "", phone)
        if not re.fullmatch(r"[0-9() .-]+", phone) or len(digits) not in (10, 11):
            raise ValidationError("Informe um telefone com DDD e 10 ou 11 dígitos.")
        return digits

    def clean_pickup_at(self):
        pickup_at = self.cleaned_data["pickup_at"]
        if pickup_at < timezone.now() + timedelta(minutes=30):
            raise ValidationError("Escolha um horário com pelo menos 30 minutos de antecedência.")
        if not time(7) <= timezone.localtime(pickup_at).time() <= time(19):
            raise ValidationError("A retirada está disponível entre 7h e 19h.")
        return pickup_at

    def clean(self):
        cleaned_data = super().clean()
        unavailable = any(
            name.startswith("quantity_") and quantity not in ("", "0") and name not in self.fields
            for name, quantity in self.data.items()
        )
        if unavailable:
            raise ValidationError("Um dos produtos ficou indisponível. Revise a encomenda.")
        if not self.errors and not self.selected_products:
            raise ValidationError("Indique a quantidade de pelo menos um produto.")
        return cleaned_data
