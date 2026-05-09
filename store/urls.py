from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_page, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('category/<slug:slug>/', views.category_products, name='category'),
    path('pet-service/', views.pet_service, name='pet_service'),
    path('consult-vet/', views.consult_vet, name='consult_vet'),
    path('consult-doctor/', views.consult_doctor, name='consult_doctor'),
    path('search/', views.search, name='search'),
      path('shop/', views.shop, name='shop'),
      path('track-order/', views.track_order, name='track_order'),
path('return-order/', views.return_order, name='return_order'),
]