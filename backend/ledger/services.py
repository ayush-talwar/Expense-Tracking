from django.db import transaction
from .models import Category, HouseHold, Membership

DEFAULT_CATEGORIES = [
    ('Groceries', Category.Kind.EXPENSE),
    ('EMIs', Category.Kind.EXPENSE),
    ('Others', Category.Kind.EXPENSE),
    ('Salary', Category.Kind.INCOME),
    ('Other income', Category.Kind.INCOME),
]

@transaction.atomic
def create_household(user, name):
  household = HouseHold.objects.create(name=name)
  Membership.objects.create(user=user, household=household, role=Membership.Role.OWNER)
  Category.objects.bulk_create(
    [Category(household=household, name=name, kind=kind) for name,kind in DEFAULT_CATEGORIES]
  )
  return household

def get_user_households(user):
  return HouseHold.objects.filter(memberships__user=user).order_by("memberships__joined_at", "id")

def get_default_household(user):
  return get_user_households(user).first()