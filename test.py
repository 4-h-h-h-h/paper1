import gurobipy as gp
import pandas as pd
from datetime import datetime, timedelta

# 读取 ev_data.xlsx 文件
ev_data = pd.read_excel("ev_data_2.xlsx")
timesteps_tr = []
# 确认数据已读取并查看前几行
print(ev_data.head())

# 定义电价和服务费
peak_price = 0.9141  # 峰时电价 (元/千瓦时)
peak_service_fee = peak_price * 0.12  # 峰时电价的服务费 (元/千瓦时)

off_peak_price = 0.6771  # 平时电价 (元/千瓦时)
off_peak_service_fee = off_peak_price * 0.33  # 平时电价的服务费 (元/千瓦时)

valley_price = 0.27  # 谷时电价 (元/千瓦时)
valley_service_fee = valley_price * 2.89  # 谷时电价的服务费 (元/千瓦时)

# 定义时间段
time_periods = [
    ('2020-11-16 00:00:00', '2020-11-16 08:00:00', valley_price + valley_service_fee),  # 00:00-08:00 谷时
    ('2020-11-16 08:00:00', '2020-11-16 09:00:00', peak_price + peak_service_fee),  # 08:00-09:00 峰时
    ('2020-11-16 09:00:00', '2020-11-16 11:00:00', off_peak_price + off_peak_service_fee),  # 09:00-11:00 平时
    ('2020-11-16 11:00:00', '2020-11-16 13:00:00', valley_price + valley_service_fee),  # 11:00-13:00 谷时
    ('2020-11-16 13:00:00', '2020-11-16 17:00:00', off_peak_price + off_peak_service_fee),  # 13:00-17:00 平时
    ('2020-11-16 17:00:00', '2020-11-16 21:00:00', off_peak_price + off_peak_service_fee),  # 17:00-21:00 平时
    ('2020-11-16 21:00:00', '2020-11-16 22:30:00', peak_price + peak_service_fee),  # 21:00-22:30 峰时
    ('2020-11-16 22:30:00', '2020-11-17 00:00:00', valley_price + valley_service_fee)  # 22:30-00:00 谷时
]

# 创建数据框
price_data = pd.DataFrame(time_periods, columns=['Start Time', 'End Time', 'Price (Yuan/kWh)'])
price_data['Start Time'] = pd.to_datetime(price_data['Start Time'])
price_data['End Time'] = pd.to_datetime(price_data['End Time'])

# 按15分钟划分的时间步
timesteps = pd.date_range('2020-11-16 00:00:00', '2020-11-17 00:00:00', freq='15Min')

# 为每个时间段分配一个数字标签
labels = range(1, len(timesteps) + 1)
time_labels = pd.Series(labels, index=timesteps)
print(time_labels)


# 为每个时间步计算电价并按标签匹配
def get_price_for_timestep(t):
    """根据时间步 t 返回对应的电价"""
    # 通过时间标签来确定电价
    label = time_labels.get(t)
    if label:
        for index, row in price_data.iterrows():
            # 比较时间段的标签来匹配
            if row['Start Time'] <= t < row['End Time']:
                return row['Price (Yuan/kWh)']
    return 0  # 如果时间不在任何电价段内


# 创建模型
m = gp.Model("EV_Charging_Optimization")
model_resolution = 0.25  # 15分钟为单位，0.25小时
m.Params.LogToConsole = 0  # 禁止输出日志

# 初始化充电功率和充电状态的字典
P_ch = {}
y = {}


# 定义目标函数
def myobj(P_ch, get_price_for_timestep, model_resolution, ev_data, timesteps_tr):
    total_sum = 0
    for t in timesteps_tr:
        for tr in range(len(ev_data)):
            total_sum += P_ch[tr][t] * get_price_for_timestep(t) * model_resolution
    return total_sum


# 遍历每个充电会话，从 ev_data 中读取数据
for tr in range(len(ev_data)):
    plugintime = pd.to_datetime(ev_data['START_ROUNDED_CET'][tr])
    plugouttime = pd.to_datetime(ev_data['STOP_ROUNDED_CET_lim'][tr])
    volume = ev_data['VOL'][tr]  # 充电需求
    # timesteps_tr = [t for t in timesteps if t >= plugintime and t < plugouttime]  # 计算会话期间的时间步

    for t in timesteps:
        if plugintime <= t < plugouttime:
            timesteps_tr.append(t)

    # 根据充电类型决定最大功率
    if ev_data['TYPE'][tr] == 'slow':
        max_power = 6
        min_power = 2
    elif ev_data['TYPE'][tr] == 'fast':
        max_power = 50
        min_power = 10
    else:  # 超充
        max_power = 300
        min_power = 30

    # 创建每个充电会话的充电功率变量
    P_ch[tr] = m.addVars(timesteps_tr, lb=0, ub=max_power, name=f"P_ch_{tr}")
    y[tr] = m.addVars(timesteps_tr, vtype=gp.GRB.BINARY, name=f"y_{tr}")

# 为每个充电会话添加约束条件

# 1. 每个充电会话的充电功率与充电状态变量的关系
for tr in range(len(ev_data)):
    for t in timesteps:
        m.addConstr(P_ch[tr][t] <= max_power * y[tr][t])
        m.addConstr(P_ch[tr][t] >= min_power * y[tr][t])

# 2. 满足充电需求的约束
for tr in range(len(ev_data)):
    timesteps_tr = [t for t in timesteps if
                    pd.to_datetime(ev_data['START_ROUNDED_CET'][tr]) <= t < pd.to_datetime(
                        ev_data['STOP_ROUNDED_CET_lim'][tr])]
    volume = ev_data['VOL'][tr]  # 充电需求
    m.addConstr(gp.quicksum(P_ch[tr][t] * model_resolution for t in timesteps_tr) == volume)

# 目标函数：最小化充电成本（电量乘以电价）
m.setObjective(myobj(P_ch, get_price_for_timestep, model_resolution, ev_data, timesteps), gp.GRB.MINIMIZE)

m.update()
m.setParam('outPutFlag', 0)
m.optimize()  # 求解模型

# 输出结果
if m.status == gp.GRB.OPTIMAL:
    print(f"最小充电成本为: {m.objVal} 元")
    for tr in range(len(ev_data)):
        for t in timesteps:
            if P_ch[tr][t].x > 0:
                print(f"充电会话 {tr + 1} 在时间 {t} 的充电功率为 {P_ch[tr][t].x} kW")
else:
    print("未找到最优解")
