# -*- coding:utf-8 -*-
# author:linxueru 
# datetime:2025/5/7 12:20 
# software: PyCharm
# desc:
import re
import json
import pandas as pd
import joblib
import numpy as np
import matplotlib.pyplot as plt
from power import get_charging_parameters

# 解决画图中文不能显示—————————————————————————————————————————————————————————————————————————————————————————————————————
plt.rcParams['font.family'] = ['sans-serif']
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False  # 显示负号
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']


def getcsv(fr):
    a = pd.read_csv(fr, encoding='utf8')
    return a


def getExcel(fr, sn):
    a = pd.read_excel(fr, sheet_name=sn)
    return a


def writeExcel(a, fw, sn):
    a.to_excel(fw, sheet_name=sn, encoding='utf_8_sig', index=False)

import math

# 读取数据
ev_data = pd.read_excel('ev_data_test1.xlsx')
# ev_data['TR_NO'] = list(range(len(ev_data)))
ev_data.index = list(range(len(ev_data)))
print(ev_data)
start_soc =[]
vol = []
cap = []
c_rate = []
for tr in range(len(ev_data.index)):
    start_soc.append(ev_data['start_soc'][tr])
    vol.append(ev_data['vol'][tr])
    cap.append(ev_data['cap'][tr])
    c_rate.append(ev_data['c_rate'][tr])
#  (start_soc)
# a,time = get_charging_parameters(0.5,8)
# print(a)
# print(time)
# 参数初始化
T_max = 30
# num_cars = 10
num_cars = len(ev_data.index)
num_guns = 23
arrival_times = [0] * num_cars
# initial_SOCs = [20, 30, 40, 20, 60, 70, 40, 30, 20, 20]
initial_SOCs = start_soc
Eqmax = [100] * num_cars
max_power_cars = [200] * num_cars  # 假设固定功率
charging_power = []

current_time = 0
gun_availability = [True] * num_guns
charging_times = [None] * num_cars  # 每辆车的充电记录
charging_cars = []  # 正在充电的车辆索引
finished_cars = []  # 完成充电的车辆索引

while len(finished_cars) < num_cars:
    # 1. 更新枪头：检查是否有车完成充电
    for car_index in charging_cars[:]:  # 用[:]避免迭代中修改列表
        start, end, power, gun_index = charging_times[car_index]
        if end < current_time:
            gun_availability[gun_index] = True
            charging_cars.remove(car_index)
            finished_cars.append(car_index)

    # 2. 检查空闲枪头
    free_guns = [i for i, available in enumerate(gun_availability) if available]

    # 3. 分配充电任务给未充电的车辆
    for gun_index in free_guns:
        # 找到还没充过电的车（不在 charging_cars 和 finished_cars 中）
        for car_index in range(num_cars):
            if car_index not in charging_cars and car_index not in finished_cars and arrival_times[car_index] <= current_time:
                # charging_power = max_power_cars[car_index]

                # duration =  (100 - initial_SOCs[car_index]) / 100 * Eqmax[car_index] / charging_power * 60

                # finish_time = current_time + math.ceil(duration)

                # 引入get_charging_parameters函数后，直接获取充电时间不需要再平均计算
                charging_power1, duration = get_charging_parameters(initial_SOCs[car_index]/100, c_rate[car_index])
                finish_time = current_time + math.ceil(duration)
                for i in charging_power1:
                    charging_power.append(i)

                charging_times[car_index] = (current_time, finish_time, charging_power, gun_index)
                gun_availability[gun_index] = False
                charging_cars.append(car_index)
                charging_power = []
                break  # 每次枪头只分配一辆车

    current_time += 1
wait_time = np.zeros((2,num_cars))
# 输出结果
for i, record in enumerate(charging_times):
    start, end, power, gun = record
    # 统计每辆车的等待充电时间
    wait_time[0][i] = i
    wait_time[1][i] = start
    print(f"车辆{i+1}: 开始={start}, 结束={end}, 功率={power}kW, 枪头={gun}")




# 统计每个枪头、每个时刻的功率（构建 gun_power 矩阵）
# T_max = max([end for (start, end, power, gun) in charging_times])
gun_power = np.zeros((T_max +1, num_guns))  # 行是时间，列是枪号

for (start, end, power, gun) in charging_times:
    t1 = 0
    for t in range(start, end + 1):
        if t < T_max:
            gun_power[t][gun] = power[t1]
        t1 += 1

# 打印结果：每个时刻，每个枪的功率
print("\n每个枪头每个时刻的功率：")
for t in range(T_max + 1):
    power_str = ", ".join([f"{gun_power[t][g]:.1f}kW" for g in range(num_guns)])
    print(f"时刻 {t}: {power_str}")

# 把gun_power矩阵转成excel表格
gun_power_df = pd.DataFrame(
    gun_power,
    columns=[f"枪号_{g}" for g in range(num_guns)],  # 列名：枪号_0, 枪号_1, ...
    index=pd.Index(range(T_max + 1), name="时间")    # 索引名：时间
)

# 添加"总功率"列（所有枪头的功率总和）
gun_power_df["总功率(kW)"] = gun_power_df.sum(axis=1)

# 保存为 Excel 文件
excel_filename = "枪头功率数据.xlsx"
gun_power_df.to_excel(excel_filename, sheet_name="功率数据")