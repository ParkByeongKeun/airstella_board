from threading import Thread, Lock
import serial
import pyautogui
from sensor_list import SENSOR_DICT
pyautogui.FAILSAFE = False
from collections import defaultdict
import re

# 나중에 음수로 오면 error이니깐 -> 핸들링 작업 해야함


class UartDataThread(Thread):
    def __init__(self, controller, view):
        Thread.__init__(self)
        self.view = view
        self.buffer = ""  
        self.last_processed_line = ""

        self.serialport = serial.Serial('/dev/ttyAMA3', 115200, timeout=0.1)
        self.two_pos = [[0,0],[0,0]]
        self.last_x = 0                             # 근데 흠...
        self.last_y = 0
        self.x = 0
        self.y = 0
        self.TVOC = 1.0
        self.CO2 = 0
        self.PM1 = 0
        self.PM25 = 0
        self.PM10 = 0
        self.CH2O = 0
        self.Sm = 0
        self.NH3 = 0
        self.CO = 0
        self.NO2 = 0
        self.H2S = 0
        self.LIGHT = 0
        self.SOUND = 0
        self.Rn = 0
        self.O3 = 0
        self.temperature = 0
        self.humidity = 0
        self.controller = controller
        self.lock = Lock()
        
        self.TVOC_level = 0                 # 0 - 제대로 된 센서 값을 받아오지 못하는 것이다.
        self.CO2_level = 0                  # 1 - 좋음
        self.PM1_level = 0
        self.PM25_level = 0                 # 2 - 보통
        self.PM10_level = 0                 # 3 - 나쁨
        self.CH2O_level = 0                 # 4 - 아주 나쁨
        self.Sm_level = 0
        self.NH3_level = 0
        self.CO_level = 0
        self.NO2_level = 0
        self.H2S_level = 0
        self.LIGHT_level = 0
        self.SOUND_level = 0
        self.Rn_level = 0
        self.O3_level = 0

        self.controller.TVOC = -1
        self.controller.CO2 = -1
        self.controller.PM1 = -1
        self.controller.PM25 = -1
        self.controller.PM10 = -1
        self.controller.CH2O = -1
        self.controller.Sm = -1
        self.controller.NH3 = -1
        self.controller.CO = -1
        self.controller.NO2 = -1
        self.controller.H2S = -1
        self.controller.LIGHT = -1
        self.controller.SOUND = -1
        self.controller.Rn = -1
        self.controller.O3 = -1
        self.controller.temperature = -100
        self.controller.humidity = -1
        
    # def show_data(self):
    #     print(self.TVOC)
    #     print(self.CO2)
        
        
    def run(self):
        while True:
            self.lock.acquire()
            try:
                raw_line = self.serialport.readline()
                if raw_line:
                    line = raw_line.decode('utf-8').strip()
                    self.parse_line(line)
            except Exception as e:
                print(f"Error reading serial data: {e}")
            finally:
                self.lock.release()

    def parse_line(self, line):
        clean_line = line.replace('\t', '').strip()
        if ':' in clean_line:
            key, value = clean_line.split(':', 1)
            key = key.strip().strip('"')
            value = value.strip().strip('"')
            value = value.replace(',', '')

            if value.isdigit():
                value = int(value)
            else:
                try:
                    value = float(value)
                except ValueError:
                    pass

            if str(value).endswith('"'):
                value = str(value).rstrip('"')

            self.process_parsed_data(key, value)

    def process_parsed_data(self, key, value):

        if key == "Board_Serial_Num":
            self.controller.Board_Serial_Num = value
        
        elif key == "CO2_ppm":
            self.controller.CO2 = float(value)
            self.CO2 = float(value)

        elif key == "PM2008_PM1.0_GRIMM":
            self.controller.PM1 = float(value)
            self.PM1 = float(value)

        elif key == "PM2008_PM2.5_GRIMM":
            self.controller.PM25 = float(value)
            self.PM25 = float(value)

        elif key == "PM2008_PM10_GRIMM":
            self.controller.PM10 = float(value)
            self.PM10 = float(value)

        elif key == "RS9A_Val":
            self.controller.Rn = float(value)
            self.Rn = float(value)

        elif key == "RS9A_ROU":
            self.controller.ROU = float(value)

        else:
            print(f"Unknown key: {key}, value: {value}")



        self.last_x = 0
        self.last_y = 0
        self.ROU = float(0)
        self.Board_Serial_Num = ''
        self.TVOC = float(0)
        self.CH2O = float(0)
        self.Sm = float(0)
        self.NH3 = float(0)
        self.CO = float(0)
        self.NO2 = float(0)
        self.H2S = float(0)
        self.LIGHT = float(0)
        self.SOUND = float(0)
        self.O3 = float(0)
        self.temperature = float(0)
        self.humidity = float(0)
        
        
        self.controller.TVOC = float(0)
        self.controller.CH2O = float(0)
        self.controller.Sm = float(0)
        self.controller.NH3 = float(0)
        self.controller.CO = float(0)
        self.controller.NO2 = float(0)
        self.controller.H2S = float(0)
        self.controller.LIGHT = float(0)
        self.controller.SOUND = float(0)
        self.controller.O3 = float(0)
        self.controller.temperature = float(0)
        self.controller.humidity = float(0)
        
        for k, v in SENSOR_DICT.items():
            if k == 'TVOC':
                if self.TVOC >= 0:
                    if self.TVOC < v[2]:
                        self.controller.TVOC_level = 1
                        continue
                    elif self.TVOC < v[3]:
                        self.controller.TVOC_level = 2
                        continue
                    elif self.TVOC < v[4]:
                        self.controller.TVOC_level = 3
                        continue
                    else:
                        self.controller.TVOC_level = 4
                        continue
                else:
                    self.controller.TVOC_level = 0
                    print('TVOC error')
                    continue
            elif k == 'CO2':
                if self.CO2 >= 0:
                    if self.CO2 < v[2]:
                        self.controller.CO2_level = 1
                        continue
                    elif self.CO2 < v[3]:
                        self.controller.CO2_level = 2
                        continue
                    elif self.CO2 < v[4]:
                        self.controller.CO2_level = 3
                        continue
                    else:
                        self.controller.CO2_level = 4
                        continue
                else:
                    self.controller.CO2_level = 0
                    print('CO2 error')
                    continue
            elif k == 'PM1':
                if self.PM1 >= 0:
                    if self.PM1 < v[2]:
                        self.controller.PM1_level = 1
                        continue
                    elif self.PM1 < v[3]:
                        self.controller.PM1_level = 2
                        continue
                    elif self.PM1 < v[4]:
                        self.controller.PM1_level = 3
                        continue
                    else:
                        self.controller.PM1_level = 4
                        continue
                else:
                    self.controller.PM1_level = 0
                    print('PM1 error')
                    continue
            elif k == 'PM25':
                if self.PM25 >= 0:
                    if self.PM25 < v[2]:
                        self.controller.PM25_level = 1
                        continue
                    elif self.PM25 < v[3]:
                        self.controller.PM25_level = 2
                        continue
                    elif self.PM25 < v[4]:
                        self.controller.PM25_level = 3
                        continue
                    else:
                        self.controller.PM25_level = 4
                        continue
                else:
                    self.controller.PM25_level = 0
                    print('PM25 error')
                    continue
            elif k == 'PM10':
                if self.PM10 >= 0:
                    if self.PM10 < v[2]:
                        self.controller.PM10_level = 1
                        continue
                    elif self.PM10 < v[3]:
                        self.controller.PM10_level = 2
                        continue
                    elif self.PM10 < v[4]:
                        self.controller.PM10_level = 3
                        continue
                    else:
                        self.controller.PM10_level = 4
                        continue
                else:
                    self.controller.PM10_level = 0
                    print('PM10 error')
                    continue
            elif k == 'CH2O':
                if self.CH2O >= 0:
                    if self.CH2O < v[2]:
                        self.controller.CH2O_level = 1
                        continue
                    elif self.CH2O < v[3]:
                        self.controller.CH2O_level = 2
                        continue
                    elif self.CH2O < v[4]:
                        self.controller.CH2O_level = 3
                        continue
                    else:
                        self.controller.CH2O_level = 4
                        continue
                else:
                    self.controller.CH2O_level = 0
                    print('CH2O error')
                    continue
            elif k == 'SM':
                if self.Sm >= 0:
                    if self.Sm < v[2]:
                        self.controller.Sm_level = 1
                        continue
                    elif self.Sm < v[3]:
                        self.controller.Sm_level = 2
                        continue
                    elif self.Sm < v[4]:
                        self.controller.Sm_level = 3
                        continue
                    else:
                        self.controller.Sm_level = 4
                        continue
                else:
                    self.controller.Sm_level = 0
                    print('SM error')
                    continue
            elif k == 'NH3':
                if self.NH3 >= 0:
                    if self.NH3 < v[2]:
                        self.controller.NH3_level = 1
                        continue
                    elif self.NH3 < v[3]:
                        self.controller.NH3_level = 2
                        continue
                    elif self.NH3 < v[4]:
                        self.controller.NH3_level = 3
                        continue
                    else:
                        self.controller.NH3_level = 4
                        continue
                else:
                    self.controller.NH3_level = 0
                    print('NH3 error')
                    continue
            elif k == 'CO':
                if self.CO >= 0:
                    if self.CO < v[2]:
                        self.controller.CO_level = 1
                        continue
                    elif self.CO < v[3]:
                        self.controller.CO_level = 2
                        continue
                    elif self.CO < v[4]:
                        self.controller.CO_level = 3
                        continue
                    else:
                        self.controller.CO_level = 4
                        continue
                else:
                    self.controller.CO_level = 0
                    print('CO error')
                    continue
            elif k == 'NO2':
                if self.NO2 >= 0:
                    if self.NO2 < v[2]:
                        self.controller.NO2_level = 1
                        continue
                    elif self.NO2 < v[3]:
                        self.controller.NO2_level = 2
                        continue
                    elif self.NO2 < v[4]:
                        self.controller.NO2_level = 3
                        continue
                    else:
                        self.controller.NO2_level = 4
                        continue
                else:
                    self.controller.NO2_level = 0
                    print('NO2 error')
                    continue
            elif k == 'H2S':
                if self.H2S >= 0:
                    if self.H2S < v[2]:
                        self.controller.H2S_level = 1
                        continue
                    elif self.H2S < v[3]:
                        self.controller.H2S_level = 2
                        continue
                    elif self.H2S < v[4]:
                        self.controller.H2S_level = 3
                        continue
                    else:
                        self.controller.H2S_level = 4
                        continue
                else:
                    self.controller.H2S_level = 0
                    print('H2S error')
                    continue
            elif k == 'LIGHT':
                if self.LIGHT >= 0:
                    if self.LIGHT < v[2]:
                        self.controller.LIGHT_level = 1
                        continue
                    elif self.LIGHT < v[3]:
                        self.controller.LIGHT_level = 2
                        continue
                    elif self.LIGHT < v[4]:
                        self.controller.LIGHT_level = 3
                        continue
                    else:
                        self.controller.LIGHT_level = 4
                        continue
                else:
                    self.controller.LIGHT_level = 0
                    print('LIGHT error')
                    continue
            elif k == 'SOUND':
                if self.SOUND >= 0:
                    if self.SOUND < v[2]:
                        self.controller.SOUND_level = 1
                        continue
                    elif self.SOUND < v[3]:
                        self.controller.SOUND_level = 2
                        continue
                    elif self.SOUND < v[4]:
                        self.controller.SOUND_level = 3
                        continue
                    else:
                        self.controller.SOUND_level = 4
                        continue
                else:
                    self.controller.SOUND_level = 0
                    print('SOUND error')
                    continue
            elif k == 'RN':
                if self.Rn >= 0:
                    if self.Rn < v[2]:
                        self.controller.Rn_level = 1
                        continue
                    elif self.Rn < v[3]:
                        self.controller.Rn_level = 2
                        continue
                    elif self.Rn < v[4]:
                        self.controller.Rn_level = 3
                        continue
                    else:
                        self.controller.Rn_level = 4
                        continue
                else:
                    self.controller.Rn_level = 0
                    print('RN error')
                    continue
            elif k == 'O3':
                if self.O3 >= 0:
                    if self.O3 < v[2]:
                        self.controller.O3_level = 1
                        continue
                    elif self.O3 < v[3]:
                        self.controller.O3_level = 2
                        continue
                    elif self.O3 < v[4]:
                        self.controller.O3_level = 3
                        continue
                    else:
                        self.controller.O3_level = 4
                        continue
                else:
                    self.controller.O3_level = 0
                    print('O3 error')
                    continue
            else:
                print('uart k, v 에서 잘못되었다... 왜?')


###################################### self.serial_str ######################################
# 0 - touch x
# 1 - touch y
# 2 - TVOC
# 3 - CO2
# 4 - PM2.5
# 5 - PM10
# 6 - CH2O
# 7 - Sm
# 8 - NH3
# 9 - CO
# 10 - NO2
# 11 - H2S
# 12 - Light
# 13 - Sound
# 14 - Rn
# 15 - O3
# 16 - Temperature
# 17 - Humidity
