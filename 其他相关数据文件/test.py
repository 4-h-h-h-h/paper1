import numpy as np
import math

from scipy.integrate import simpson
from scipy.optimize import minimize
soc = 0
battery_type = 1
end_soc = 0.5
cap = 100
battery_data = { #优化充电时间
            1: {  # 100kWh/8C电池
                'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9,
                      0.95, 1.0],
                'a': [800, 800, 800, 800, 800, 800, 800, 700, 700, 700, 660, 620, 600, 560, 500, 400, 260, 160, 120, 60, 0],
                'b': [0.00, 0.43, 0.85, 1.28, 1.70, 2.13, 2.55, 2.97, 3.44, 3.91, 4.38, 4.88, 5.40, 5.93, 6.50, 7.13, 7.90, 9.07, 10.95, 13.45, 18.45]
            }
    }
# 1. 检查电池类型有效性
if battery_type not in battery_data:
    raise ValueError(f"无效电池类型 {battery_type}，可选型号: {list(battery_data.keys())}")

# 2. 提取对应数据
data = battery_data[battery_type]
c = np.array(data['c'])
a = np.array(data['a'])
b = np.array(data['b'])

# 3. 输入有效性检查
if np.min(c) < 0 or np.max(c) > 1:
    raise ValueError("SOC值范围必须为0~1")
soc_clamped = np.clip(soc, 0.0, 1.0)
time_max = b.max()
time_put = []
power = np.interp(soc_clamped, c, a)
time_in = np.interp(soc_clamped, c, b)
# time_put.append(time_in)
power_put = [round(power, 2)]
time_out = b[-1]
time = time_out - time_in
tr = math.ceil(time)
for i in range(tr):
    time_put.append(time_in)
    time_in = time_in + 1
    if time_in >= time_max:
        power_put.append(0)
        time_put.append(b[-1])
    else:
        power_turn = np.interp(time_in, b, a)
        power_turn = round(power_turn, 2)
        power_put.append(power_turn)

# print(power_put)
# print(time_put)
# if len(power_put) == len(time_put):
#     print(1)
# 4. 添加计算充电量的函数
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

# 5. 计算充电量
total_energy = calculate_energy(power_put, time_put)

# 6. 输出结果
print(f"功率序列: {power_put}")
print(f"时间序列: {time_put}")
print(f"计算的总充电能量: {total_energy:.2f} kWh")
print(f"电池标称容量: {cap} kWh")

# 7. 验证能量匹配
if abs(total_energy - cap) < 1.0:  # 允许1kWh的误差
    print("能量计算验证通过!")
else:
    print(f"警告: 计算能量({total_energy:.2f}kWh)与电池容量({cap}kWh)差异较大!")