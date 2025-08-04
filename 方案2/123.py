import numpy as np
import pandas as pd
import math
from power import get_charging_parameters
from GunPowerData import simulate_charging


ev_data = pd.read_excel('ev_data_test1.xlsx')
wait_time, gun_power = simulate_charging(ev_data)
print(wait_time)
print(gun_power[0])