from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from .models import Register, Product
from .forms import ProductForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

def home(request):
    products = Product.objects.all()
    return render(request, 'body/home.html', {'products': products})

def register_view(request):
    if request.method == "POST":
        full_name = request.POST.get("full_name")   
        number = request.POST.get("number")         
        username = request.POST.get("username")     
        password = request.POST.get("password")     

        # basic validation
        if not (full_name and number and username and password):
            messages.error(request, "Please fill all fields.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("register")

        #
        user = User.objects.create_user(username=username, password=password)
        user.first_name = full_name
        user.save()

        # create Register profile with phone number
        Register.objects.create(user=user, phone=number)

        messages.success(request, "Account created successfully. Please log in.")
        return redirect("login")

    # GET
    return render(request, "body/register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")  # name="username"
        password = request.POST.get("password")  # name="password"

        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password. Try again.")
            return redirect("login")

    # GET
    return render(request, "body/login.html")


def logout_view(request):
    auth_logout(request)
    messages.info(request, "Logged out.")
    return redirect("login")

def product_list(request):
    # optional category filter via ?category=smartphone
    category = request.GET.get('category')
    if category:
        products = Product.objects.filter(category=category).order_by('-created_at')
    else:
        products = Product.objects.all().order_by('-created_at')
    categories = Product.CATEGORY_CHOICES
    return render(request, 'body/product_list.html', {
        'products': products,
        'categories': categories,
        'selected_category': category,
    })

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'body/product_detail.html', {'product': product})

# Only allow staff (admin) to manage products:
def staff_required(user):
    return user.is_staff

@login_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product created.')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'body/product_form.html', {'form': form, 'action': 'Create'})

@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated.')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)
    return render(request, 'body/product_form.html', {'form': form, 'action': 'Update'})

@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('product_list')
    return render(request, 'body/product_confirm_delete.html', {'product': product})

# Prediction Model
import pandas as pd
import pickle, os
from datetime import datetime

# Get the absolute path to the .pkl file inside the app
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'gadget\gadget_price_predictor.pkl')

# Load the model once
with open('gadget\gadget_price_predictor.pkl', 'rb') as f:
    model = pickle.load(f)

def predict_view(request):
    predicted_price = None

    if request.method == 'POST':
        # Get form data
        brand = request.POST.get('brand')
        category = request.POST.get('category')
        battery_life = float(request.POST.get('battery_life'))
        screen_size = float(request.POST.get('screen_size'))
        storage_capacity = int(request.POST.get('storage_capacity'))
        ram = int(request.POST.get('ram'))
        camera_quality = int(request.POST.get('camera_quality'))
        operating_system = request.POST.get('operating_system')
        weight = float(request.POST.get('weight'))
        launch_date_str = request.POST.get('launch_date')
        launch_date = datetime.strptime(launch_date_str, '%Y-%m-%d')
        gadget_age = (datetime.now() - launch_date).days

        # Prepare DataFrame
        new_device = pd.DataFrame([{
            'Brand': brand,
            'Category': category,
            'Battery Life': battery_life,
            'Screen Size': screen_size,
            'Storage Capacity': storage_capacity,
            'RAM': ram,
            'Camera Quality': camera_quality,
            'Operating System': operating_system,
            'Weight': weight,
            'Gadget Age': gadget_age
        }])

        # Predict
        predicted_price = model.predict(new_device)[0]

    return render(request, 'body/predict.html', {'predicted_price': predicted_price})