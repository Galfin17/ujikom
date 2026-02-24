from django.db import models
from django.utils import timezone
from products.models import Product


class Transaction(models.Model):
    """Model untuk transaksi penjualan"""

    code = models.CharField(max_length=20, unique=True, verbose_name="Kode Transaksi")
    total_amount = models.DecimalField(
        max_digits=15, decimal_places=2, default=0, verbose_name="Total"
    )
    payment_amount = models.DecimalField(
        max_digits=15, decimal_places=2, default=0, verbose_name="Jumlah Bayar"
    )
    change_amount = models.DecimalField(
        max_digits=15, decimal_places=2, default=0, verbose_name="Kembalian"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="Catatan")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Transaksi"
        verbose_name_plural = "Transaksi"
        ordering = ["-created_at"]

    def __str__(self):
        return self.code

    def save(self, *args, **kwargs):
        # Generate transaction code if not exists
        if not self.code:
            today = timezone.now()
            prefix = today.strftime("TRX%Y%m%d")
            # Get last transaction today
            last_trx = (
                Transaction.objects.filter(code__startswith=prefix)
                .order_by("-code")
                .first()
            )

            if last_trx:
                # Extract number and increment
                last_num = int(last_trx.code[-4:])
                new_num = last_num + 1
            else:
                new_num = 1

            self.code = f"{prefix}{new_num:04d}"

        super().save(*args, **kwargs)

    @property
    def formatted_total(self):
        return f"Rp {self.total_amount:,.0f}".replace(",", ".")

    @property
    def formatted_payment(self):
        return f"Rp {self.payment_amount:,.0f}".replace(",", ".")

    @property
    def formatted_change(self):
        return f"Rp {self.change_amount:,.0f}".replace(",", ".")


class TransactionItem(models.Model):
    """Model untuk item/detail transaksi"""

    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Transaksi",
    )
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, verbose_name="Produk"
    )
    # Snapshot data produk saat transaksi
    product_name = models.CharField(max_length=200, verbose_name="Nama Produk")
    price = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Harga Satuan"
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="Jumlah")
    subtotal = models.DecimalField(
        max_digits=15, decimal_places=2, verbose_name="Subtotal"
    )

    class Meta:
        verbose_name = "Item Transaksi"
        verbose_name_plural = "Item Transaksi"

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"

    def save(self, *args, **kwargs):
        # Auto calculate subtotal
        self.subtotal = self.price * self.quantity
        super().save(*args, **kwargs)

    @property
    def formatted_price(self):
        return f"Rp {self.price:,.0f}".replace(",", ".")

    @property
    def formatted_subtotal(self):
        return f"Rp {self.subtotal:,.0f}".replace(",", ".")
