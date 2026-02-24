from django.db import models


class Category(models.Model):
    """Model untuk kategori produk/menu"""

    name = models.CharField(max_length=100, verbose_name="Nama Kategori")
    description = models.TextField(blank=True, null=True, verbose_name="Deskripsi")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategori"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """Model untuk produk/menu makanan"""

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        verbose_name="Kategori",
    )
    name = models.CharField(max_length=200, verbose_name="Nama Produk")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Harga")
    stock = models.PositiveIntegerField(default=0, verbose_name="Stok")
    description = models.TextField(blank=True, null=True, verbose_name="Deskripsi")
    is_active = models.BooleanField(default=True, verbose_name="Aktif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Produk"
        verbose_name_plural = "Produk"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def formatted_price(self):
        """Return formatted price in Rupiah"""
        return f"Rp {self.price:,.0f}".replace(",", ".")
