from django.urls import path
from .views import *

app_name = 'enhancer'

urlpatterns = [
    path('', PublicContribListView.as_view(), name='index'),
    path('create/', PublicContribCreateView.as_view(), name='create'),
    path('<slug:slug>/', PublicContribDetailView.as_view(), name='get'),
    path('<slug:slug>/edit/', PublicContribUpdateView.as_view(), name='edit'),
    path('<slug:slug>/del/', PublicContribDeletelView.as_view(), name='del'),
]