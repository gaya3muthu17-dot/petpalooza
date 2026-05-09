from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, null=True, blank=True
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    stock = models.IntegerField(default=0)
    weight = models.CharField(max_length=50, blank=True)
    brand = models.CharField(max_length=100, blank=True)
    flavor = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name


class VetSpeciality(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='specialities/')

    def __str__(self):
        return self.name