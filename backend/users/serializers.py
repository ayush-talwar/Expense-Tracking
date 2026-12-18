from rest_framework import serializers
from django.contrib.auth.models import User
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from ledger.services import create_household
class RegisterSerializer(serializers.ModelSerializer):
  password = serializers.CharField(write_only=True)
  password2 = serializers.CharField(write_only=True)
  
  class Meta:
    model = User
    fields = ["id", "username", "email", "password", "password2"]
    
  def validate(self, data):
    if data["password"] != data["password2"]:
      raise serializers.ValidationError("Both Passwords don't match")
    validate_password(data["password"])
    return data
  
  @transaction.atomic
  def create(self, validated_data):
    user = User.objects.create_user(
      username = validated_data["username"],
      email = validated_data["email"],
      password = validated_data["password"]
    )
    create_household(user, f"{user.username}'s Household")
    return user