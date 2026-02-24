from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.db import transaction as db_transaction
from decimal import Decimal
import json

from products.models import Product, Category
from .models import Transaction, TransactionItem


@login_required
def pos(request):
    """Halaman kasir/POS"""
    products = (
        Product.objects.filter(is_active=True, stock__gt=0)
        .select_related("category")
        .order_by("category__name", "name")
    )

    categories = Category.objects.all()

    context = {
        "products": products,
        "categories": categories,
    }
    return render(request, "transactions/pos.html", context)


@require_POST
@login_required
def checkout(request):
    """Proses checkout transaksi"""
    try:
        data = json.loads(request.body)
        cart_items = data.get("items", [])
        payment_amount = Decimal(str(data.get("payment", 0)))

        if not cart_items:
            return JsonResponse({"success": False, "message": "Keranjang kosong!"})

        with db_transaction.atomic():
            # Create transaction
            trx = Transaction()
            trx.save()  # Save to generate code

            total_amount = Decimal("0")

            for item in cart_items:
                product = Product.objects.select_for_update().get(pk=item["product_id"])
                quantity = int(item["quantity"])

                # Check stock
                if product.stock < quantity:
                    return JsonResponse(
                        {
                            "success": False,
                            "message": f"Stok {product.name} tidak mencukupi! Tersisa: {product.stock}",
                        }
                    )

                # Create transaction item
                subtotal = product.price * quantity
                TransactionItem.objects.create(
                    transaction=trx,
                    product=product,
                    product_name=product.name,
                    price=product.price,
                    quantity=quantity,
                    subtotal=subtotal,
                )

                # Reduce stock
                product.stock -= quantity
                product.save()

                total_amount += subtotal

            # Update transaction totals
            trx.total_amount = total_amount
            trx.payment_amount = payment_amount
            trx.change_amount = payment_amount - total_amount
            trx.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": "Transaksi berhasil!",
                    "transaction": {
                        "id": trx.pk,
                        "code": trx.code,
                        "total": float(trx.total_amount),
                        "payment": float(trx.payment_amount),
                        "change": float(trx.change_amount),
                    },
                }
            )

    except Product.DoesNotExist:
        return JsonResponse({"success": False, "message": "Produk tidak ditemukan!"})
    except Exception as e:
        return JsonResponse(
            {"success": False, "message": f"Terjadi kesalahan: {str(e)}"}
        )


@login_required
def transaction_list(request):
    """List riwayat transaksi"""
    transactions = Transaction.objects.prefetch_related("items").order_by("-created_at")

    # Filter by date
    date_from = request.GET.get("date_from")
    date_to = request.GET.get("date_to")

    if date_from:
        transactions = transactions.filter(created_at__date__gte=date_from)
    if date_to:
        transactions = transactions.filter(created_at__date__lte=date_to)

    # Search by code
    search = request.GET.get("search")
    if search:
        transactions = transactions.filter(code__icontains=search)

    context = {
        "transactions": transactions,
        "date_from": date_from or "",
        "date_to": date_to or "",
        "search_query": search or "",
    }
    return render(request, "transactions/transaction_list.html", context)


@login_required
def transaction_detail(request, pk):
    """Detail transaksi"""
    trx = get_object_or_404(Transaction.objects.prefetch_related("items"), pk=pk)
    return render(request, "transactions/transaction_detail.html", {"transaction": trx})


@login_required
def print_receipt(request, pk):
    """Cetak struk"""
    trx = get_object_or_404(Transaction.objects.prefetch_related("items"), pk=pk)
    return render(request, "transactions/receipt.html", {"transaction": trx})
