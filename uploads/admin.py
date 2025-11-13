from django.contrib import admin
from .models import Upload

@admin.register(Upload)
class UploadAdmin(admin.ModelAdmin):
    list_display = ('id', 'original_name', 'mime_type', 'extension', 'size_bytes', 'is_image', 'created_at')
    readonly_fields = ('sha256',)
