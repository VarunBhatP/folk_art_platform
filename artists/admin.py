from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import ArtistProfile, Artwork, Comment, Cart, CartItem, Order, OrderItem

class ArtistProfileInline(admin.StackedInline):
    model = ArtistProfile
    can_delete = False
    verbose_name_plural = 'Artist Profile'

class UserAdmin(BaseUserAdmin):
    inlines = (ArtistProfileInline,)

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(ArtistProfile)
class ArtistProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'location', 'is_verified', 'export_compliance_status', 'created_at']
    list_filter = ['export_compliance_status', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'location']
    readonly_fields = ['is_verified', 'verification_progress']

@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'art_form', 'price', 'is_for_sale', 'views', 'created_at']
    list_filter = ['art_form', 'is_for_sale', 'created_at']
    search_fields = ['title', 'description', 'artist__user__username']
    readonly_fields = ['views']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['artwork', 'user', 'content', 'created_at']
    list_filter = ['created_at']
    search_fields = ['content', 'user__username', 'artwork__title']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_items', 'total_price', 'created_at']
    readonly_fields = ['total_items', 'total_price']

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'artwork', 'quantity', 'subtotal', 'added_at']
    readonly_fields = ['subtotal']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'payment_id']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'artwork', 'quantity', 'price']
