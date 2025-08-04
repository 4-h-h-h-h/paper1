import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # Windows系统
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 原始数据（新数据，电池容量100kWh）
soc = np.array([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100])  # SOC (%)
max_power = np.array([800, 800, 800, 800, 800, 800, 800, 700, 700, 700, 660, 620, 600, 560, 500, 400, 260, 160, 120, 60, 0])  # 最大功率 (kW)
time_original = np.array([0.00, 0.38, 0.75, 1.13, 1.50, 1.88, 2.25, 2.63, 3.05, 3.48,
                          3.91, 4.37, 4.85, 5.35, 5.88, 6.48, 7.23, 8.39, 10.26, 12.76, 17.76])  # 原始时间 (min)

# 目标电池容量（改为100kWh）
target_energy_kWh = 100.0

# 定义能量计算函数（基于时间间隔）
def calculate_energy(time_deltas, power_data):
    time_cumulative = np.cumsum(np.concatenate([[0], time_deltas]))  # 从0开始累加
    return np.sum(0.5 * (power_data[1:] + power_data[:-1]) * np.diff(time_cumulative)) / 60

# 定义优化目标函数（优化时间间隔）
def objective(time_deltas):
    energy = calculate_energy(time_deltas, max_power)
    return abs(energy - target_energy_kWh)

# 约束条件：时间间隔必须非负（保证单调性）
constraints = {'type': 'ineq', 'fun': lambda x: x}

# 初始猜测：原始时间数据的差分（间隔）
initial_deltas = np.diff(time_original)

# 优化时间间隔
result = minimize(
    objective,
    initial_deltas,
    method='SLSQP',
    constraints=constraints,
    options={'maxiter': 1000, 'ftol': 1e-6}
)

# 检查优化是否成功
if not result.success:
    raise ValueError("优化失败！请检查约束条件或初始猜测。")

# 计算优化后的累计时间（从0开始累加）
time_deltas_optimized = result.x
time_optimized = np.cumsum(np.concatenate([[0], time_deltas_optimized]))

# 计算优化后的能量
energy_optimized = calculate_energy(time_deltas_optimized, max_power)

# 打印结果
print("优化结果：")
print(f"原始总能量: {calculate_energy(np.diff(time_original), max_power):.2f} kWh")
print(f"优化后总能量: {energy_optimized:.2f} kWh")
print("\n优化后的时间数据（分钟）:")
for soc_val, t_original, t_optimized in zip(soc, time_original, time_optimized):
    print(f"SOC {soc_val}%: 原始时间 = {t_original:.2f} min, 优化时间 = {t_optimized:.2f} min")

# 可视化对比
plt.figure(figsize=(10, 5))
plt.plot(soc, time_original, 'o-', label='原始时间')
plt.plot(soc, time_optimized, 's-', label='优化时间')
plt.xlabel('SOC (%)')
plt.ylabel('时间 (min)')
plt.title('原始 vs 优化后的充电时间 (电池容量100kWh)')
plt.legend()
plt.grid()
plt.show()



