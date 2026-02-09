# -*- coding: utf-8 -*-
"""
Created on Wed Sep 18 10:04:01 2024

@author: 3720769
"""

# devices/urls.py

from django.urls import path
from devices import views

urlpatterns = [
    path("", views.Devices_index, name="Devices_index"),
    path("<str:pk>/", views.Device_detail, name="Device_detail"),
    path("delete/<str:pk>/", views.Delete_device_instruction, name="Delete_device_instruction"),
]
