from rest_framework import serializers
from .models import Category, HouseHold
from .services import get_default_household

class CategorySerializer(serializers.ModelSerializer):
  class Meta:
    model = Category
    fields = ['id', 'name', 'kind', 'household']
    read_only_fields = ['id', 'household']
  
  def validate_name(self, name):
    household = get_default_household(self.context["request"].user)
    is_duplicate = Category.objects.filter(household=household, name__iexact=name)
    if is_duplicate:
      raise serializers.ValidationError("Category already exists within the househole")
    else:
      return name
