from rest_framework import permissions, generics
from .serializers import RegisterSerializer

# Create your views here.
class RegisterView(generics.CreateAPIView):
  permission_classes = [permissions.AllowAny]
  authentication_classes = []
  serializer_class = RegisterSerializer