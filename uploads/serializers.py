from rest_framework import serializers
from .models import Upload
from .validators import validate_file_upload

class UploadSerializer(serializers.ModelSerializer):
    file = serializers.FileField(write_only=True)
    id = serializers.IntegerField(read_only=True)
    file_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Upload
        fields = [
            'id', 'file', 'file_url', 'original_name', 'mime_type',
            'extension', 'size_bytes', 'sha256', 'is_image', 'created_at',
        ]
        read_only_fields = [
            'id', 'file_url', 'original_name', 'mime_type', 'extension',
            'size_bytes', 'sha256', 'is_image', 'created_at'
        ]

    def get_file_url(self, obj):
        request = self.context.get('request')
        if not request:
            return obj.file.url
        return request.build_absolute_uri(obj.file.url)

    def create(self, validated_data):
        file_obj = validated_data.pop('file')
        filename = getattr(file_obj, 'name', 'uploaded')


        meta = validate_file_upload(file_obj, filename)
        upload = Upload.objects.create(
            file=file_obj,
            original_name=meta['sanitized_name'],
            extension=meta['extension'],
            mime_type=meta['mime_type'],
            size_bytes=meta['size_bytes'],
            sha256=meta['sha256'],
            is_image=meta['is_image'],
        )
        return upload
