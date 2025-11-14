from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
# Create your views here.


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        if not password or  len(password) < 8 or not email:
            return render(request, 'home.html', {'error': 'Both email and password is required.', 'success': None})
        
        # try to authenticate the user
        user_verified = authenticate(request, username=email, password=password)
        if not user_verified:
            return render(request, 'home.html', {'error': 'Invalid email or password.', 'success': None})
        
        # at this point login was successful
        login(request, user_verified)
        return redirect('index1')
    

    return render(request, 'home.html', {"error": None, "success" : "Your signup was successful" })

    return render(request, 'home.html', {})

@login_required(login_url='home')
def home_view(request):
    return render(request, 'index1.html', {})

def signup_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2 or len(password1) < 8:
            return render(request, 'signup.html', {'error': 'Both password must match.', 'success': None})
        try:
            signup_user = User.objects.create_user(
                username=email, email=email, password=password1)
            signup_user.save()
        except Exception as e:
            print(e)
            return render(request, 'signup.html', {'error': e, 'success': None})

    return render(request, 'signup.html', {"error": None, "success" : "Your signup was successful" })

def logout_view(request):
    logout(request)
    return redirect("home")