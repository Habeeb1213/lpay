from django.contrib import admin
from .models import Client, Transaction, Profile

# Register your models here.
admin.site.register(Client)
admin.site.register(Transaction)
admin.site.register(Profile)