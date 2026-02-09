# -*- coding: utf-8 -*-
"""
Created on Sun Sep 29 11:54:29 2024

@author: 3720769
"""
import subprocess
import os
import urllib.request
import pandas as pd
import datetime
import threading
import time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Vispero_Timers.settings")
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
from devices.models import Device

from app_server import AppServer

class DevicesGestor():
    def __init__(self):
        self._lock = threading.Lock()

    def get_all(self):
        with self._lock:
            return Device.objects.all().order_by("Satus_Result")

    def delete_all(self):
        with self._lock:
            Device.objects.all().delete()

    def is_device_registered(self, Name):
        self.device_inServer = True
        with self._lock:
            try:
                temp = Device.objects.get(Name_ID=Name)
                if isinstance(temp, Device):
                    self.device_inServer = True
            except:
                self.device_inServer = False
            return self.device_inServer

class DeviceGestor:

    def __init__(self, Name, Running_Time):
        """
        validate data in the server and in the excell

        Parameters
        ----------
        Name : TYPE
            DESCRIPTION.

        Returns
        -------
        None.

        """
        self.Name = Name
        self._lock = threading.Lock()
        configurations_devices = pd.read_excel('Devices_Places.xlsx',
                                              dtype={'Name': str,
                                                     'Station': str, 
                                                     "Description":str},
                                              comment='#')
        
        configurations_device = configurations_devices[configurations_devices['Name'] == Name]
        self.create_device_inserver(configurations_device, Name, Running_Time)

    def create_device_inserver(self, configurations_device, name, Running_Time):
        """
        name: name of the new device
        ----------
        configurations_device : method
            create a new device in the model database. insert inicials
            configurations.

        Returns
        -------
        None.

        """
        with self._lock:
            now = datetime.datetime.now()
            last_update = datetime.time(now.hour,
                                        now.minute,
                                        now.second
                                        )
            if len(configurations_device)==0:
                self.Device_Model = Device(Name_ID = name, 
                                           description_place = "Uknow",
                                           Station = "Uknow",
                                           Status_Conection = True,
                                           Satus_Result = "running",
                                           Running_Time = Running_Time,
                                           Last_Update = last_update
                                           )
            else:
                self.Device_Model = Device(Name_ID = name, 
                                           description_place = configurations_device["Description"].to_string(),
                                           Station = configurations_device["Station"].to_string(),
                                           Status_Conection = True,
                                           Satus_Result = "running",
                                           Running_Time = Running_Time,
                                           Last_Update = last_update
                                           )
            self.Device_Model.save()

    def update_status(self, Status_Conection, Satus_Result, Running_Time):
        """
        update dinamic data in the model database.
        values as status conection, status result, running time will be afectedy.
        
        Returns
        -------
        None.

        """
        with self._lock:
            self.Device_Model.Status_Conection = Status_Conection
            self.Device_Model.Satus_Result = Satus_Result
            self.Device_Model.Running_Time = Running_Time
            now = datetime.datetime.now()
            self.Device_Model.Last_Update = datetime.time(now.hour,
                                                          now.minute,
                                                          now.second
                                                          )
            self.Device_Model.save()

    def update_status_conection(self, Status_Conection):
        """
        update conection data in the model database.
        values as status conection, status result, running time will be afectedy.

        Returns
        -------
        None.

        """
        with self._lock:
            self.Device_Model.Status_Conection = Status_Conection
            self.Device_Model.save()

    def update_status_result(self, Satus_Result):
        """
        update conection data in the model database.
        values as status conection, status result, running time will be afectedy.

        Returns
        -------
        None.

        """
        with self._lock:
            self.Device_Model.Satus_Result = Satus_Result
            self.Device_Model.save()

    def get_conection(self):
        """
        get variable status conection of the device from the server

        Returns
        -------
        a pack containing all the registed information such as: 
        status conection, status result, running time

        """
        with self._lock:
            return self.Device_Model.Status_Conection

    def get_status_result(self):
        """
        get variable status conection of the device from the server

        Returns
        -------
        a pack containing all the registed information such as: 
        status conection, status result, running time

        """
        with self._lock:
            return self.Device_Model.Satus_Result

    def get_Last_Update(self):
        """
        get variable last time update  of the device from the server

        Returns
        -------
        a pack containing all the registed information such as: 
        status conection, status result, running time

        """
        with self._lock:
            return self.Device_Model.Last_Update

    def delete(self):
        """
        if a delection of the device ocours from the view layer this
        instance will be self deleted

        Returns
        -------
            None.

        """
        pass


class Gestor(AppServer, DevicesGestor):
    web_server = False
    devices_following = dict()
    def __init__(self):
        self.min_minute_to_update = 1
        self.max_minute_to_update = 3
        IP_link_device_app = '192.168.1.5'
        Port_link_device_app = 9525
        AppServer.__init__(self, IP_link_device_app, Port_link_device_app)
        DevicesGestor.__init__(self)
        self.timer_delete_devices = threading.Timer(0.5, self.delete_all)
        self.timer_delete_devices.start()
        self.timer_delete_devices .join()
        if (isinstance(Gestor.web_server, bool)):
            try:
                if (urllib.request.urlopen("http://localhost:8000/devices/").getcode() == 200):
                    print("server already started")
            except:
                Gestor.web_server = subprocess.Popen(['python', 'manage.py', 'runserver'])
                print("server launched")
        self.thread_update_device = threading.Thread(target=self.update_device)
        self.thread_follow_conection = threading.Thread(target=self.follow_conection)
        self.thread_follow_conection.start()
        self.thread_update_device.start()

    def update_device(self):
        while True:
            time.sleep(2)
            for message in range(0, len(self.mesages_queue)):
                message = self.mesages_queue.pop()
                if self.is_new_device(message.get("Name")):
                    if not(self.is_device_registered(message.get("Name"))):
                        new_device = DeviceGestor(message.get("Name"),
                                                  message.get("Running_Time"))
                        Gestor.devices_following[message.get("Name")] = new_device
                else:  
                    if Gestor.devices_following.get(message.get("Name")).get_status_result() == "fail":
                        Satus_Result = "fail"
                    elif message.get("Running_Time").hour >= 1:
                        Satus_Result = "pass"
                    else:
                        Satus_Result = "running"
                    Gestor.devices_following.get(message.get("Name")).update_status(True,
                                                                        Satus_Result,
                                                                        message.get("Running_Time"))

    def is_new_device(self, device_name):
        is_new = True
        for  key, value in Gestor.devices_following.items():
            if device_name == key:
                is_new = False
                break
        return is_new

    def follow_conection(self):
        while True:
            time.sleep(2)
            devices_following_updated = list()
            for key, device in Gestor.devices_following.items():
                if self.is_device_registered(device.Name):
                    if device.get_status_result() == "running":
                        now = datetime.datetime.now()
                        last_update = device.get_Last_Update()
                        
                        last_update = datetime.datetime.combine(now,
                                                                last_update
                                                                )
                        dif_now_update = now - last_update
                        dif_min = (dif_now_update.total_seconds() / 60)
                        if dif_min >= self.min_minute_to_update:
                            device.update_status_conection(False)
                            if dif_min >= self.max_minute_to_update:
                                device.update_status_result("fail")
                else:
                    print(f"device {device.Name} removed from following")
                    devices_following_updated.append(key)
            for key_remove in devices_following_updated:
                Gestor.devices_following.pop(key_remove)
                
                
