# feedback/admin.py

from django.contrib import admin
from .models import Feedback

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Feedback model.
    """
    list_display = ('subject', 'user_display', 'email', 'rating', 'submitted_at')
    list_filter = ('rating', 'submitted_at')
    search_fields = ('subject', 'message', 'name', 'email')
    readonly_fields = ('user', 'name', 'email', 'subject', 'message', 'rating', 'submitted_at') # Make fields read-only in admin

    fieldsets = (
        (None, {
            'fields': ('subject', 'message', 'rating')
        }),
        ('User Information', {
            'fields': ('user', 'name', 'email'),
            'classes': ('collapse',) # Collapse this section by default
        }),
        ('Timestamp', {
            'fields': ('submitted_at',),
            'classes': ('collapse',)
        }),
    )

    def user_display(self, obj):
        """
        Custom method to display user information in list_display.
        """
        if obj.user:
            return obj.user.username
        return obj.name or 'Anonymous'
    user_display.short_description = 'Submitted By' # Column header in admin list

