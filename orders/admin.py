from django.contrib import admin
from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product'] # Improves performance for many products
    extra = 0 # Prevents displaying extra empty forms by default

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Corrected 'total_price' to 'total_amount' and added 'paid'
    list_display = [
        'id', 
        'user', 
        'address', 
        'total_amount', 
        'paid',         
        'payment_status', 
        'order_status', 
        'created', 
        'updated'
    ]
    
    # Added 'paid' to filters for easier sorting
    list_filter = ['paid', 'payment_status', 'order_status', 'created', 'updated'] 
    
    search_fields = ['user__username', 'id', 'razorpay_order_id']
    
    inlines = [OrderItemInline]
    
    # Corrected 'total_price' to 'total_amount' and added 'paid' to readonly_fields
    readonly_fields = (
        'razorpay_order_id', 
        'razorpay_payment_id', 
        'razorpay_signature', 
        'created', 
        'updated', 
        'total_amount', 
        'paid'          
    )

    # Optional: Add fieldsets for better organization in the admin detail view
    fieldsets = (
        (None, {
            'fields': (
                'user', 
                'address', 
                'total_amount', 
                'paid', 
                'payment_status', 
                'order_status'
            ),
        }),
        ('Razorpay Information', {
            'fields': (
                'razorpay_order_id', 
                'razorpay_payment_id', 
                'razorpay_signature'
            ),
            'classes': ('collapse',) # Makes this section collapsible
        }),
        ('Timestamps', {
            'fields': (
                'created', 
                'updated'
            ),
            'classes': ('collapse',)
        }),
    )