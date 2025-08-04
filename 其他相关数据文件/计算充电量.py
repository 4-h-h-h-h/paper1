import numpy as np
import math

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
time =  np.array([0.00000, 0.50000, 1.00000, 1.50000, 2.00000, 2.50000, 3.00000, 3.53333, 4.10476, 4.67619, 5.26443, 5.88943, 6.54516, 7.23482, 7.98954, 8.87842, 10.09055, 11.99531, 14.85245, 19.29689, 32.63023])
power =  np.array([360, 360, 360, 360, 360, 360, 360, 315, 315, 315, 297, 279, 270, 252, 225, 180, 117, 72, 54, 27, 0])
total_energy = calculate_energy(power, time)
print(total_energy)
