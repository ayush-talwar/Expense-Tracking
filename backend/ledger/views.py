from rest_framework import generics
from rest_framework.exceptions import ValidationError
from .models import Category
from .serializers import CategorySerializer
from .services import get_default_household, get_user_households

class CategoryListCreateView(generics.ListCreateAPIView):
  serializer_class = CategorySerializer
  
  def get_queryset(self):
    return Category.objects.filter(household__in=get_user_households(self.request.user))

  def perform_create(self, serializer):
    household = get_default_household(self.request.user)
    if not household:
      raise ValidationError("You don't belong to any HouseHold yet!")
    serializer.save(household=household)