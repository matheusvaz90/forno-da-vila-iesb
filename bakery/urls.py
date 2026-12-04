from django.urls import path

from . import views


app_name = "bakery"
urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("encomendar/", views.place_order, name="order"),
    path("pedido/<uuid:order_id>/", views.confirmation, name="confirmation"),
]
