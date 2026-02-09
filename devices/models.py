from django.db import models



# Create your models here.
class Device(models.Model):
    Name_ID = models.CharField(max_length=50, unique=True, primary_key=True)
    description_place = models.TextField(null=True)
    Station = models.CharField(max_length=5, null=True)
    Status_Conection = models.BooleanField(null=True)
    Satus_Result = models.CharField(max_length=5, null=True)
    Running_Time = models.TimeField(null=True)
    Last_Update = models.TimeField(null=True)