from django.urls import path
from .views import homeView
urlpatterns = [
    path('', homeView, name = 'Hello_page'),
    path('shop/', homeView, name = 'Hello_page'),
]
