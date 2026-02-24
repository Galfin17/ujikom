from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.db.models import Sum, Count
from django.utils import timezone
from .models import Category, Product
from .forms import CategoryForm, ProductForm, RegisterForm
from transactions.models import Transaction


def register(request):
    """Halaman registrasi akun baru"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Selamat datang, {user.get_full_name() or user.username}! Akun berhasil dibuat.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})



@login_required
def dashboard(request):
    """Dashboard utama dengan statistik"""
    today = timezone.now().date()

    # Statistik
    total_products = Product.objects.filter(is_active=True).count()
    total_categories = Category.objects.count()
    low_stock_products = Product.objects.filter(is_active=True, stock__lt=10).count()

    # Transaksi hari ini
    today_transactions = Transaction.objects.filter(created_at__date=today)
    today_sales = today_transactions.aggregate(
        total=Sum("total_amount"), count=Count("id")
    )

    # Produk terbaru
    recent_products = Product.objects.filter(is_active=True).order_by("-created_at")[:5]

    # Transaksi terbaru
    recent_transactions = Transaction.objects.order_by("-created_at")[:5]

    context = {
        "total_products": total_products,
        "total_categories": total_categories,
        "low_stock_products": low_stock_products,
        "today_sales_total": today_sales["total"] or 0,
        "today_sales_count": today_sales["count"] or 0,
        "recent_products": recent_products,
        "recent_transactions": recent_transactions,
    }
    return render(request, "dashboard.html", context)


# ============ CATEGORY VIEWS ============


@login_required
def category_list(request):
    """List semua kategori"""
    categories = Category.objects.annotate(product_count=Count("products")).order_by(
        "name"
    )
    return render(request, "products/category_list.html", {"categories": categories})


@login_required
def category_create(request):
    """Tambah kategori baru"""
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Kategori berhasil ditambahkan!")
            return redirect("category_list")
    else:
        form = CategoryForm()
    return render(
        request,
        "products/category_form.html",
        {"form": form, "title": "Tambah Kategori"},
    )


@login_required
def category_edit(request, pk):
    """Edit kategori"""
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Kategori berhasil diupdate!")
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)
    return render(
        request, "products/category_form.html", {"form": form, "title": "Edit Kategori"}
    )


@login_required
def category_delete(request, pk):
    """Hapus kategori"""
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        messages.success(request, "Kategori berhasil dihapus!")
        return redirect("category_list")
    return render(
        request, "products/category_confirm_delete.html", {"category": category}
    )


# ============ PRODUCT VIEWS ============


@login_required
def product_list(request):
    """List semua produk"""
    products = Product.objects.select_related("category").order_by("name")

    # Filter by category
    category_id = request.GET.get("category")
    if category_id:
        products = products.filter(category_id=category_id)

    # Filter by status
    status = request.GET.get("status")
    if status == "active":
        products = products.filter(is_active=True)
    elif status == "inactive":
        products = products.filter(is_active=False)

    # Search
    search = request.GET.get("search")
    if search:
        products = products.filter(name__icontains=search)

    categories = Category.objects.all()

    context = {
        "products": products,
        "categories": categories,
        "selected_category": category_id,
        "selected_status": status,
        "search_query": search or "",
    }
    return render(request, "products/product_list.html", context)


@login_required
def product_create(request):
    """Tambah produk baru"""
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Produk berhasil ditambahkan!")
            return redirect("product_list")
    else:
        form = ProductForm()
    return render(
        request, "products/product_form.html", {"form": form, "title": "Tambah Produk"}
    )


@login_required
def product_edit(request, pk):
    """Edit produk"""
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Produk berhasil diupdate!")
            return redirect("product_list")
    else:
        form = ProductForm(instance=product)
    return render(
        request,
        "products/product_form.html",
        {"form": form, "title": "Edit Produk", "product": product},
    )


@login_required
def product_delete(request, pk):
    """Hapus produk"""
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Produk berhasil dihapus!")
        return redirect("product_list")
    return render(request, "products/product_confirm_delete.html", {"product": product})
