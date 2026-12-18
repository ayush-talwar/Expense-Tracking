from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db.models import Q
from django.db.models.functions import Lower
from decimal import Decimal

# Create your models here.
class HouseHold(models.Model):
  name = models.CharField(max_length=255)
  created_at = models.DateTimeField(auto_now_add=True)
  
  def __str__(self):
    return self.name
  
class Membership(models.Model):
  class Role(models.TextChoices):
    OWNER = 'owner', 'Owner'
    MEMBER = 'member', 'Member'
  user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships')
  household = models.ForeignKey(HouseHold, on_delete=models.CASCADE, related_name='memberships')
  role = models.CharField(max_length=10, choices=Role.choices, default=Role.MEMBER)
  joined_at = models.DateTimeField(auto_now_add=True)
  
  class Meta:
    constraints = [models.UniqueConstraint(fields=['user','household'], name="unique_membership"),]
    
  def __str__(self):
    return f"{self.user} in {self.household} ({self.role})"
  
class Category(models.Model):
  class Kind(models.TextChoices):
    EXPENSE = 'expense', 'Expense'
    INCOME = 'income', 'Income'
  
  household = models.ForeignKey(HouseHold, on_delete=models.CASCADE, related_name="categories")
  name = models.CharField(max_length=100)
  kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.EXPENSE)
  
  class Meta:
    verbose_name_plural = 'categories'
    ordering = ['name']
    constraints = [
      models.UniqueConstraint(Lower('name'), 'household', name="unique_category_name_per_household")
      ]
    
  def __str__(self):
    return self.name
  
class Transaction(models.Model):
  class Type(models.TextChoices):
    EXPENSE = 'expense', 'Expense'
    INCOME = 'income', 'Income'
  
  household = models.ForeignKey(HouseHold, on_delete=models.CASCADE, related_name="transactions")
  created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="transactions")
  category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="transactons")
  type = models.CharField(max_length=10, choices=Type.choices)
  title = models.CharField(max_length=150)
  amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
  date = models.DateField()
  note = models.TextField(blank=True)
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)
  
  class Meta:
    ordering = ['-date', 'id']
    indexes = [models.Index(fields=['household', '-date'], name="txn_household_date_idx")]
    constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name="txn_amount_positive")]
    
  def __str__(self):
    return f'{self.title} {self.amount}'