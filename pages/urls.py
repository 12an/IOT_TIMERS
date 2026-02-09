# -*- coding: utf-8 -*-
"""
Created on Tue Sep 17 22:05:47 2024

@author: 3720769
"""

# pages/urls.py

from django.urls import path
from pages import views

urlpatterns = [
    path("", views.home, name='home'),
]