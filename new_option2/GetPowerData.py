import numpy as np
import math
from BatteryData import get_battery_data

def calculate_energy(power_values, time_values):
    """
    计算充电总能量（梯形法积分）
    参数:
        power_values: 功率数组 (kW)
        time_values: 时间数组 (min)
    返回:
        总能量 (kWh)
    """
    # 确保数组长度一致
    min_len = min(len(power_values), len(time_values))
    power_values = power_values[:min_len]
    time_values = time_values[:min_len]

    # 计算能量 (kW·min)
    energy_kWmin = np.trapz(power_values, time_values)

    # 转换为kWh
    return energy_kWmin / 60

def get_power_data(soc, battery_type):
    soc_o_data, power_o_data, time_o_data = get_battery_data(battery_type)
    # 3. 输入有效性检查
    if np.min(soc_o_data) < 0 or np.max(soc_o_data) > 1:
        raise ValueError("SOC值范围必须为0~1")
    soc_clamped = np.clip(soc, 0.0, 1.0)
    time_max = time_o_data.max()
    time_put = []
    power = np.interp(soc_clamped, soc_o_data, power_o_data)
    time_in = np.interp(soc_clamped, soc_o_data, time_o_data)
    # time_put.append(time_in)
    power_put = [round(power, 4)]
    time_out = time_o_data[-1]
    time = time_out - time_in
    tr = math.ceil(time)
    for i in range(tr):
        time_put.append(time_in)
        time_in = time_in + 1
        if time_in >= time_max:
            power_put.append(0)
            time_put.append(time_o_data[-1])
        else:
            power_turn = np.interp(time_in, time_o_data, power_o_data)
            power_turn = round(power_turn, 2)
            power_put.append(power_turn)
    # 5. 计算充电量
    total_energy = calculate_energy(power_put, time_put)
    # print(total_energy)


    return  power_put, time

