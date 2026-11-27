from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('apply/', views.apply, name='apply'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('er-diagram/', views.er_diagram, name='er_diagram'),
]
