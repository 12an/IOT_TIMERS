# projects/views.py

from django.shortcuts import render
from devices.models import Device
blink = False


def Devices_index(request):
    global blink    
    devices = Device.objects.all().order_by("Satus_Result")
    blink=not(blink)
    context = {
        "devices": devices,
        "blink_status": blink
    }
    return render(request, "devices/Devices_index.html", context)



def Device_detail(request, pk):
    device = Device.objects.get(Name_ID=pk)
    context = {
        "device": device
    }
    return render(request, "devices/Device_detail.html", context)


def Delete_device_instruction(request, pk):
    device = Device.objects.get(Name_ID=pk)
    context = {
        "device": device
    }
    return render(request, "devices/Delete_device_instruction.html", context)