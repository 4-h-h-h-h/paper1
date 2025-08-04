import numpy as np
import pandas as pd
import math
from GetPowerData import get_power_data



def simulate_charging(ev_data):
    """
    电动汽车充电调度模拟

    参数:
    ev_data -- 包含电动汽车信息的DataFrame，列包括:
                ['start_soc', 'vol', 'cap', 'c_rate']

    返回:
    charging_times -- 每辆车的充电记录 (开始时间, 结束时间, 功率曲线, 枪号)
    gun_power -- 每个枪头在每个时间点的功率矩阵 (时间 x 枪号)
    """
    # 重置索引
    ev_data.index = list(range(len(ev_data)))
    start_soc = []
    vol = []
    cap = []
    c_rate = []
    for tr in range(len(ev_data.index)):
        start_soc.append(ev_data['start_soc'][tr])
        vol.append(ev_data['vol'][tr])
        cap.append(ev_data['cap'][tr])
        c_rate.append(ev_data['c_rate'][tr])
    T_max = 60
    num_cars = len(ev_data.index)
    num_guns = 5 # 充电枪个数，要与main文件中的充电枪数对齐
    initial_SOCs = start_soc
    arrival_times = [0] * num_cars
    Eqmax = [100] * num_cars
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
                if car_index not in charging_cars and car_index not in finished_cars and arrival_times[
                    car_index] <= current_time:

                    # 引入get_charging_parameters函数后，直接获取充电时间不需要再平均计算
                    charging_power1, duration = get_power_data(initial_SOCs[car_index] / 100,
                                                                        c_rate[car_index])
                    finish_time = current_time + math.ceil(duration)
                    for i in charging_power1:
                        charging_power.append(i)

                    charging_times[car_index] = (current_time, finish_time, charging_power, gun_index)
                    gun_availability[gun_index] = False
                    charging_cars.append(car_index)
                    charging_power = []
                    break  # 每次枪头只分配一辆车

        current_time += 1
    # wait_time = np.zeros((2, num_cars))

    # 输出结果
    for i, record in enumerate(charging_times):
        start, end, power, gun = record
        # 统计每辆车的等待充电时间
        # wait_time[0][i] = i
        # wait_time[1][i] = start
        print(f"车辆{i + 1}: 开始={start}, 结束={end}, 功率={power}kW, 枪头={gun}")

    # 统计每个枪头、每个时刻的功率（构建 gun_power 矩阵）
    # T_max = max([end for (start, end, power, gun) in charging_times])
    gun_power = np.zeros((T_max + 1, num_guns))  # 行是时间，列是枪号
    # ch_time = []
    for (start, end, power, gun) in charging_times:
        t1 = 0
        # ch_time.append(end+1-start)
        for t in range(start, end + 1):
            if t <= T_max:
                gun_power[t][gun] = power[t1]
            t1 += 1
    # # print(ch_time)
    ch_time = [record[1]-record[0]+1 for record in charging_times]
    charging_time = pd.DataFrame(
        data = [ch_time],
        index = ['charging_time'],
        columns = range(len(ch_time))
    )
    # 创建单行的wait_time DataFrame来存储等待时间
    w_times = [record[0] for record in charging_times]  # 获取所有车辆的开始时间

    # 正确创建单行DataFrame
    wait_time = pd.DataFrame(
        data=[w_times],  # 注意这里用列表包裹，创建单行多列
        index=['wait_time'],
        columns=range(num_cars)  # 直接用数字作为列名
    )

    gun = [record[3] for record in charging_times]
    car_gun = pd.DataFrame(
        data = [gun],
        index=['gun'],
        columns=range(num_cars)
    )
    # 创建 gun_power1 DataFrame (直接转换，不添加额外行)
    gun_power1 = pd.DataFrame(
        gun_power,
        columns=range(num_guns),  # 列名为枪头编号
        index=range(T_max + 1)  # 行索引为时间步
    )
    gun_power1.index.name = 'time_step'
    # 打印结果：每个时刻，每个枪的功率
    print("\n每个枪头每个时刻的功率：")
    for t in range(T_max + 1):
        power_str = ", ".join([f"{gun_power[t][g]:.1f}kW" for g in range(num_guns)])
        print(f"时刻 {t}: {power_str}")

    return wait_time, gun_power1, car_gun, charging_time