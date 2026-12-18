import pytest
from rest_framework import status
from django.contrib.auth.models import User
from django.urls import reverse
from ledger.models import HouseHold

pytestmark = pytest.mark.django_db

PAYLOAD = {"username":"alice", "email":"abc@gmail.com", "password":"alicepass123", "password2":"alicepass123"}

#Register Tests
def test_register_user_with_hashed_password(api_client):
    new_user = api_client.post(reverse("register"), PAYLOAD, format='json')
    assert new_user.status_code == status.HTTP_201_CREATED
    user = User.objects.get(username="alice")
    assert user.password != "alicepass123"
    assert user.check_password("alicepass123")

def test_register_user_with_incorrect_confirm_password(api_client):
  payload = {**PAYLOAD, "password2": "differentpass123"}
  new_user = api_client.post(reverse("register"), payload, format='json')
  assert new_user.status_code == status.HTTP_400_BAD_REQUEST
  
def test_password_not_leak_in_response(api_client):
  new_user = api_client.post(reverse("register"), PAYLOAD, format='json')
  assert 'password' not in new_user.data
  
def test_register_user_with_duplicate_username(api_client, alice):
  new_user = api_client.post(reverse("register"), PAYLOAD, format='json')
  assert new_user.status_code == status.HTTP_400_BAD_REQUEST
  assert User.objects.filter(username="alice").count() == 1
  alice.refresh_from_db()
  assert alice.check_password("alice_pass")
  
def test_register_user_with_small_pass(api_client):
  payload = {"username":"new", "email":"sadfa@gmail.com", "password":"kd", "password2":"kd"}
  new_user = api_client.post(reverse("register"), payload, format='json')
  assert new_user.status_code == status.HTTP_400_BAD_REQUEST
  assert not User.objects.filter(username="new").exists()
  
def test_register_user_with_stale_token(api_client):
  api_client.credentials(HTTP_AUTHORIZATION="Bearer stale-token")
  payload = {"username":"new", "email":"lkdstoe@gmail.com", "password":"StrongPass123", "password2":"StrongPass123"}
  new_user = api_client.post(reverse("register"), payload, format='json')
  assert new_user.status_code == status.HTTP_201_CREATED
  
#Login Tests
CREDENTIALS = {"username":"abc", "password":"abcpass123"}
ALICE_LOGIN = {"username":"alice", "password":"alice_pass"}
LOGIN_URL = "token_obtain_pair"
REFRESH_URL = "token_refresh"

def test_user_login_returns_access_refresh_token(api_client, alice):
  res = api_client.post(reverse(LOGIN_URL), ALICE_LOGIN, format='json')
  assert res.status_code == status.HTTP_200_OK
  assert 'access' in res.data
  assert 'refresh' in res.data
  
def test_user_login_with_wrong_password(api_client, alice):
  payload = {**ALICE_LOGIN, "password":"wrong_password"}
  res = api_client.post(reverse(LOGIN_URL), payload, format='json')
  assert res.status_code == status.HTTP_401_UNAUTHORIZED
  assert 'access' not in res.data
  assert 'refresh' not in res.data
  
def test_refresh_endpoint_returns_new_access_token(api_client, alice):
  alice_login = api_client.post(reverse(LOGIN_URL), ALICE_LOGIN, format='json')
  assert alice_login.status_code == status.HTTP_200_OK
  refresh_token = alice_login.data["refresh"]
  res = api_client.post(reverse(REFRESH_URL), {"refresh":refresh_token}, format='json')
  assert res.status_code == status.HTTP_200_OK
  assert 'access' in res.data

def test_register_creates_personal_household_with_default_categories(api_client):
  payload = {'username':'newuser', 'email':'newuser@gmail.com', 'password':'newpass123', 'password2':'newpass123'}
  res = api_client.post(reverse('register'), payload, format='json')
  assert res.status_code == status.HTTP_201_CREATED
  user = User.objects.get(username='newuser')
  household = HouseHold.objects.get(memberships__user=user)
  assert household.categories.count() == 5
