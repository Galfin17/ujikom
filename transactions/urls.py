from django.urls import path
from . import views

urlpatterns = [
    path("pos/", views.pos, name="pos"),
    path("pos/checkout/", views.checkout, name="checkout"),
    path("transactions/", views.transaction_list, name="transaction_list"),
    path("transactions/<int:pk>/", views.transaction_detail, name="transaction_detail"),
    path("transactions/<int:pk>/print/", views.print_receipt, name="print_receipt"),
]
