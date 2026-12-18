from django.contrib import admin
from .models import Category, HouseHold, Membership, Transaction
# Register your models here.

admin.site.register(HouseHold)
admin.site.register(Membership)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
  list_display = ('name', 'kind', 'household')
  list_filter = ('kind',)
  
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
  list_display = ('title', 'type', 'amount', 'date', 'category', 'household')
  list_filter = ('type', 'date')