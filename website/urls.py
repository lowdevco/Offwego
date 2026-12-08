from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('explore/', views.explore, name='explore'),
    path('about/', views.about, name='about'),
    path('planner/', views.planner, name='planner'),
    path('results/', views.results, name='results'),
]
