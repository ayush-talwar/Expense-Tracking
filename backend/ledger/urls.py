from django.urls import path
from .views import CategoryListCreateView

urlpatterns = [
  path("Categories/", CategoryListCreateView.as_view(), name="category-list"),
]