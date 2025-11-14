from django.urls import path
from .views  import login_view, signup_view, home_view, logout_view

urlpatterns = [
    
    path('', home_view, name='index1'),
    path('home/', login_view, name='home'),
    path('signup/', signup_view, name='signup'),
    path('logout/', logout_view, name='logout'),
]
