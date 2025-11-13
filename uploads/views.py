from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Upload
from .serializers import UploadSerializer

class UploadViewSet(mixins.CreateModelMixin,
                    mixins.ListModelMixin,
                    mixins.RetrieveModelMixin,
                    viewsets.GenericViewSet):

    """
    POST /api/uploads/ -> authenticated users only
    GET /api/uploads/ -> paginated list, public
    GET /api/uploads/{id}/ -> detail, public
    """

    queryset = Upload.objects.all().order_by('-created_at')
    serializer_class = UploadSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        return [AllowAny()]
