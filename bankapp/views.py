from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Client, Transaction, Profile
from decimal import Decimal

def signup_page(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            return render(request, 'signup.html', {'error': 'Passwords do not match'})
        elif User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already taken'})
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            return redirect('dashboard')
    return render(request, 'signup.html')


def login_page(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


def logout_user(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    # we ensure that this portal is only accessible by a user not a superuser and if the user has access to this page  but has not yet been assigned as a Client we automatedly assign the logged in user as a Client
    logged_in_user : User = request.user
    if logged_in_user.is_superuser:
        return redirect('signup')
    
    try :
        # first query is a get query 
        bank_user = Client.objects.get_or_create(user=logged_in_user)
        return render(request, 'dashboard.html', {"client":bank_user[0]})
    except Exception as e :
        return render(request, '500.html', {})

@login_required(login_url='login')
def transfer(request):
    try : 
        sender : Client  = Client.objects.get(user=request.user)
        if request.method == 'GET':
            confirm_account = request.GET.get("confirm-account")
            if confirm_account == "yes" :
                # search for the account number
                account_number_to_verify = request.GET.get('recipient-account-number')
                try :
                    reciever = Client.objects.get(account_number=account_number_to_verify)
                    if reciever.user == request.user : 
                        return render(request, 'transfer.html', {'confirmed_account' : False, 'error_message' : "you can not send to your self... "})  
                    return render(request, 'transfer.html', {'confirmed_account' : True, 'reciever':reciever , "balance": sender.balance}) 
                except Client.DoesNotExist :
                    return render(request, 'transfer.html', {'confirmed_account' : False, 'error_message' : "account not found"})   
                except : 
                    # include this url pattern instead of allowing this page be the one to show the 500 error
                    return render(request, '500.html', {}) 
        
        if request.method == "POST":
            reciever_account = request.POST.get("recipient-account-number")
            sender_pin = request.POST.get("pin")
            amount_to_send = request.POST.get("amount")
            reciever = Client.objects.get(account_number = reciever_account)
            # first confirm pin 
            if not sender.pin :
                return render(request, 'transfer.html', {'confirmed_account' : True, 'error_message':"you have not set your pin yet... please set your pin before transferring", 'reciever':reciever , "balance": sender.balance})
            if sender.pin != sender_pin :
                return render(request, 'transfer.html', {'confirmed_account' : True, 'error_message':"pin not correct...also ensure you have set your pin before transferring", 'reciever':reciever , "balance": sender.balance}) 
            if sender.balance < Decimal(amount_to_send) :
                return render(request, 'transfer.html', {'confirmed_account' : True, 'error_message':f"Balance of NGN{sender.balance} not enough to cover for NGN{amount_to_send}", 'reciever':reciever , "balance": sender.balance}) 
            
            # at this point it is safe for us to conclude a transfer from one accoutn to another 
            # deduct the sender balance and then increase the reciever balance 
            sender.balance -= Decimal(amount_to_send)
            reciever.balance = reciever.balance + Decimal(amount_to_send)
            sender.save()
            reciever.save()

            # document the transaction 
            transaction : Transaction = Transaction.objects.create(initiator=sender, amount=Decimal(amount_to_send), receiver_account_number=reciever.account_number)
            transaction.save()

            return render(request, 'transfer.html', {'confirmed_account' : False , 'success_message':f"Transfer of NGN{amount_to_send} to {reciever.user.username} successful with transaction id {transaction.transaction_id}", "transfer_successful":True})
            
        return render(request, 'transfer.html', {'confirmed_account' : False })
    

    except Exception as e :
        return render(request,'transfer.html', {})

@login_required(login_url='login')
def transactions(request):
    try : 
        transactions = Transaction.objects.filter(initiator__user=request.user).order_by('-date')
        return render(request, 'transactions.html', {'transactions': transactions})
    except Exception as e :
        return render(request, '500.html', {})

@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        bio = request.POST.get('bio', '')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        date_of_birth = request.POST.get('date_of_birth', '')

        # Validation checks
        if not phone or not phone.isdigit() or len(phone) != 11:
            return render(request, 'profile.html', {'profile': profile, 'error_message': "Phone number must be exactly 11 digits.",
            })
        elif not address:
            return render(request, 'profile.html', {'profile': profile, 'error_message': "Address cannot be empty.",
            })
        elif not date_of_birth:
            return render(request, 'profile.html', { 'profile': profile, 'error_message': "Date of birth is required.",
            })

        # getting here means all conditions has been met
        profile.bio = bio
        profile.phone = phone
        profile.address = address
        profile.date_of_birth = date_of_birth
        profile.save()
        return redirect('profile')

    return render(request, 'profile.html', {'profile': profile})




@login_required(login_url='login')
def set_pin(request):
    logged_in_user : User = request.user
    if logged_in_user.is_superuser:
        return redirect('signup')
    bank_user,existed = Client.objects.get_or_create(user=logged_in_user)

    if not bank_user.pin:
        pin_set = False 
    else : 
        pin_set = True

    if request.method == 'POST':
        new_pin : str = request.POST.get("new_pin")
        confirm_pin = request.POST.get("new_pin_confirm")
        print(new_pin, confirm_pin)
        if not new_pin :
            error = "please provide your new pin"
            return render(request, 'set_pin.html', {"pin_set": pin_set, 'client' : bank_user, "error":error})
        if new_pin != confirm_pin :
            error = "both pin must match and must not be more than 4 digit"
            return render(request, 'set_pin.html', {"pin_set": pin_set, 'client' : bank_user, "error":error})
        if len(new_pin) != 4 or not new_pin.isdigit():
            error = "your new pin must be exactly 4 digit only"
            return render(request, 'set_pin.html', {"pin_set": pin_set, 'client' : bank_user, "error":error})
        if not pin_set :
            # this means the user have not set pin before 
            bank_user.pin = new_pin
            bank_user.save()
            pin_set = True 
            return render(request, 'set_pin.html', {"pin_set": pin_set, 'client' : bank_user, "success":"Pin Set Successfully"})
        
    return render(request, 'set_pin.html', {"pin_set": pin_set, 'client' : bank_user})
