from decimal import Decimal
from uuid import uuid4

from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    name = models.CharField("nome", max_length=100)
    description = models.CharField("descrição", max_length=180)
    price = models.DecimalField(
        "preço", max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    is_active = models.BooleanField("disponível", default=True)

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "produto"
        verbose_name_plural = "produtos"

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Recebido"
        READY = "ready", "Pronto para retirada"
        COLLECTED = "collected", "Retirado"
        CANCELLED = "cancelled", "Cancelado"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    customer_name = models.CharField("nome", max_length=100)
    customer_phone = models.CharField("telefone", max_length=11)
    pickup_at = models.DateTimeField("retirada")
    status = models.CharField(
        "status", max_length=12, choices=Status.choices, default=Status.RECEIVED
    )
    created_at = models.DateTimeField("recebido em", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"

    @property
    def reference(self):
        return self.id.hex[:8].upper()

    @property
    def total(self):
        return sum((item.subtotal for item in self.items.all()), Decimal("0.00"))

    def __str__(self):
        return self.reference


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name="pedido"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="produto")
    quantity = models.PositiveSmallIntegerField("quantidade", validators=[MinValueValidator(1)])
    unit_price = models.DecimalField("preço unitário", max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = "item"
        verbose_name_plural = "itens"

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.quantity} × {self.product}"
