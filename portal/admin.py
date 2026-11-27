from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Application, CustomUser, Review


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'full_name', 'email', 'phone', 'birth_date', 'is_staff']
    search_fields = ['username', 'full_name', 'email']
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные данные', {'fields': ('full_name', 'birth_date', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные данные', {'fields': ('email', 'full_name', 'birth_date', 'phone')}),
    )


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'transport', 'start_date', 'payment', 'status', 'created_at']
    list_filter = ['status', 'transport', 'payment']
    search_fields = ['user__username', 'user__full_name', 'user__email']
    date_hierarchy = 'created_at'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['id', 'application', 'user', 'rating', 'created_at']
    list_filter = ['rating']
    search_fields = ['user__username', 'user__full_name', 'text']
