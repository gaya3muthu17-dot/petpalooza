from django.contrib import admin
from .models import Product, Category

admin.site.register(Category)
admin.site.register(Product)
from .models import Product, Category, VetSpeciality

admin.site.register(VetSpeciality)