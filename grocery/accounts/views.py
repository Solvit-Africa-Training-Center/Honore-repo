from django.contrib import messages
from django.shortcuts import render, redirect
from .forms import SignupForm, LoginForm, BecomeSellerForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required

# Create your views here.
def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("login")
    else:
        form  = SignupForm()
    context = {"form":form}
    return render(request, "accounts/signup.html", context)

def login_view(request):
    if request.method == "POST":
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Authentication failed")
            return redirect("login")
    else:
        form = LoginForm()
    context = {"form":form}
    return render(request, "accounts/login.html", context)

def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def become_seller(request):
    if request.user.is_seller:
        return redirect("seller_dashboard")
    if request.method == "POST":
        form = BecomeSellerForm(request.POST, request.FILES)
        if form.is_valid():
            form.save(request.user)
            request.user.is_seller = True
            request.user.save()
            return redirect("seller_dashboard")
    else:
        form = BecomeSellerForm()
    context = {"form":form}
    return render(request, "accounts/become_seller.html", context)


