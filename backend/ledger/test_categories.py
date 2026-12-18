import pytest
from rest_framework import status
from django.urls import reverse
from .models import Category
from .services import create_household

pytestmark = pytest.mark.django_db

def make_household(user):
  return create_household(user, f"{user.username}'s Home")

def test_categorires_require_authentication(api_client):
  res = api_client.get(reverse("category-list"))
  assert res.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)
  
def test_user_sees_only_own_household_categorires(alice_client, alice, bob):
  home = make_household(alice)
  make_household(bob)
  res = alice_client.get(reverse("category-list"))
  assert res.status_code == status.HTTP_200_OK
  assert len(res.data) == 5
  assert {c['name'] for c in res.data} == {"Groceries", "EMIs", "Others", "Salary", "Other income"}
  assert all(c["household"] == home.id for c in res.data)
  
def test_create_category_assigns_requester_household(alice_client, alice):
  home = make_household(alice)
  res = alice_client.post(reverse("category-list"), {"name":"Food"}, format="json")
  assert res.status_code == status.HTTP_201_CREATED
  assert Category.objects.get(name="Food").household_id == home.id
  
def test_duplicate_category_name_rejected(alice_client, alice):
  make_household(alice)
  alice_client.post(reverse("category-list"), {"name":"Food"}, format="json")
  res = alice_client.post(reverse("category-list"), {"name":"food"}, format="json")
  assert res.status_code == status.HTTP_400_BAD_REQUEST
  
  