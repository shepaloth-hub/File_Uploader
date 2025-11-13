from django.db import models

def upload_to(instance, filename):

    from django.utils import timezone
    now = timezone.now()
    return f'uploads/{now:%Y/%m/%d}/{filename}'

class Upload(models.Model):
    file = models.FileField(upload_to=upload_to)
    original_name = models.CharField(max_length=200)
    extension = models.CharField(max_length=10)
    mime_type = models.CharField(max_length=100)
    size_bytes = models.BigIntegerField()
    sha256 = models.CharField(max_length=64)
    is_image = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Upload {self.id} - {self.original_name}'
