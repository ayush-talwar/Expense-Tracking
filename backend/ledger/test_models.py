from datetime import date
from decimal import Decimal
import pytest
from django.db import IntegrityError
from django.db import transaction as db_transaction
from .models import Category, Membership, Transaction
from .services import create_household

pytestmark = pytest.mark.django_db

def test_create_household_makes_user_owner_and_adds_default_categories(alice):
  household = create_household(alice, "Alice's HouseHold")
  membership = Membership.objects.get(user=alice, household=household)
  assert membership.role == Membership.Role.OWNER
  category_names = set(household.categories.values_list('name', flat=True))
  assert category_names == {'Groceries', 'EMIs', 'Others', 'Salary', 'Other income'}
  
def test_category_names_are_unique_per_household_ignoring_case(alice):
  household = create_household(alice, "Alice's household")
  with pytest.raises(IntegrityError):
    with db_transaction.atomic():
      Category.objects.create(household=household, name="groceries")

def test_same_category_name_is_allowed_in_different_households(alice, bob):
  house1 = create_household(alice, 'Alice Home')
  house2 = create_household(bob, 'Bob Home')
  assert house1.categories.filter(name="Groceries").exists()
  assert house2.categories.filter(name="Groceries").exists()

def test_deleting_a_category_keep_its_transactions(alice):
  household = create_household(alice, 'Alice Home')
  groceries = household.categories.get(name='Groceries')
  txn = Transaction.objects.create(household=household, created_by=alice, category=groceries, type='expense', title='Milk', amount=Decimal('42.50'), date=date(2026,12,18))
  groceries.delete()
  txn.refresh_from_db()
  assert txn.category is None
  assert txn.amount == Decimal('42.50')

@pytest.mark.parametrize('bad_amount', [Decimal('0'), Decimal('-5.00')])
def test_amount_must_be_positive_at_database_level(alice, bad_amount):
  household = create_household(alice, 'Alice Home')
  with pytest.raises(IntegrityError):
    with db_transaction.atomic():
      Transaction.objects.create(household=household, created_by=alice, type='expense', title='Bad', amount=bad_amount, date=date(2026,12,18))