# -*- coding: utf-8 -*-
"""
Created on Sun Sep 29 11:54:29 2024

@author: 3720769
"""
import os
import pandas as pd
import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Vispero_Timers.settings")
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
from devices.models import Device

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
        self.device_inServer = False
        self.validated_absence = False
        self.Name = Name
        configurations_devices = pd.read_excel('Devices_Places.xlsx',
                                              index_col=0,
                                              dtype={'Name': str,
                                                     'Station': str, 
                                                     "Description":str},
                                              comment='#')
        
        configurations_device = configurations_devices[configurations_devices['Name'] == Name]
        #validate if the device is already in the server
        try:
            temp = Device.objects.get(Name_ID=Name)
            if isinstance(temp, Device):
                self.device_inServer = True
        except:
            self.device_inServer = False
            self.validated_absence = True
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
        if self.validated_absence and not(self.device_inServer):
            if len(configurations_device)==0:
                self.Device_Model = Device(Name_ID = name, 
                                           description_place = "Uknow",
                                           Station = "Uknow",
                                           Status_Conection = True,
                                           Satus_Result = "running",
                                           Running_Time = Running_Time)
            else:
                self.Device_Model = Device(Name_ID = name, 
                                           description_place = configurations_device["Description"],
                                           Station = configurations_device["Station"],
                                           Status_Conection = True,
                                           Satus_Result = "running",
                                           Running_Time = Running_Time)
            self.Device_Model.save()

    def update_status(self, Status_Conection, Satus_Result, Running_Time):
        """
        update dinamic data in the model database.
        values as status conection, status result, running time will be afectedy.
probar si borro un dispositivo y lo actualizo por aqui
        Returns
        -------
        None.

        """
        self.Device_Model.Status_Conection = Status_Conection
        self.Device_Model.Satus_Result = Satus_Result
        self.Device_Model.Running_Time = Running_Time
        now = datetime.datetime.now()
        self.Device_Model.Last_Update = datetime.time(now.hour, now.minute, now.second)
        self.Device_Model.save()

    def update_status_conection(self, Status_Conection):
        """
        update conection data in the model database.
        values as status conection, status result, running time will be afectedy.
probar si borro un dispositivo y lo actualizo por aqui
        Returns
        -------
        None.

        """
        self.Device_Model.Status_Conection = Status_Conection
        self.Device_Model.save()

    def update_status_result(self, Satus_Result):
        """
        update conection data in the model database.
        values as status conection, status result, running time will be afectedy.
probar si borro un dispositivo y lo actualizo por aqui
        Returns
        -------
        None.

        """
        self.Device_Model.Satus_Result = Satus_Result
        self.Device_Model.save()

    def get_conection(self):
        """
        get variable status conection of the device from the server
probar si borro un dispositivo y lo actualizo por aqui
        Returns
        -------
        a pack containing all the registed information such as: 
        status conection, status result, running time

        """
        return self.Device_Model.Status_Conection

    def get_status_result(self):
        """
        get variable status conection of the device from the server
probar si borro un dispositivo y lo actualizo por aqui
        Returns
        -------
        a pack containing all the registed information such as: 
        status conection, status result, running time

        """
        return self.Device_Model.Satus_Result

    def get_Last_Update(self):
        """
        get variable last time update  of the device from the server
probar si borro un dispositivo y lo actualizo por aqui
        Returns
        -------
        a pack containing all the registed information such as: 
        status conection, status result, running time

        """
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