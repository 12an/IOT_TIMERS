# -*- coding: utf-8 -*-
"""
Created on Sat Oct  5 20:37:10 2024

@author: 3720769
"""

from managers import Gestor

if __name__ == "__main__":
    management = Gestor()
    try:
        while True:
            management.action()
    except KeyboardInterrupt:
        print("Caught keyboard interrupt, exiting")
    finally:
        management.close()