from django import template
from django.db import connection
from ..models import Device
register = template.Library()


@register.simple_tag
def Delete_device(pk):
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM devices_device WHERE Name_ID=%s",
                       [pk])