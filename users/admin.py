from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import Voter

class VoterAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone_number', 'has_voted', 'face_preview', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Voting Status', {'fields': ('phone_number', 'has_voted', 'face_photo', 'face_photo_preview')}),
    )
    readonly_fields = ('face_photo_preview',)

    @admin.display(description='Face Photo')
    def face_preview(self, obj):
        if obj.face_photo:
            return format_html('<img src="{}" width="40" height="40" style="border-radius: 50%; object-fit: cover;" />', obj.face_photo.url)
        return "No photo"

    @admin.display(description='Face Photo Preview')
    def face_photo_preview(self, obj):
        if obj.face_photo:
            return format_html('<img src="{}" width="200" height="200" style="border-radius: 12px; object-fit: cover;" />', obj.face_photo.url)
        return "No face photo uploaded"

admin.site.register(Voter, VoterAdmin)
