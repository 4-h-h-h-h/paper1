import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
import math
from GunPower import simulate_charging
from GetPowerData import calculate_energy
from GetPrices import calculate_minute_prices


ev_data = pd.read_excel('ev_data_car10.xlsx')
print(type(ev_data))
ev_data['TR_NO'] = list(range(len(ev_data)))
ev_data.index = list(range(len(ev_data)))
cap = ev_data['cap']
start_soc = ev_data['start_soc']
start_time = ev_data['start_time']
end_soc = ev_data['end_soc']
c_rate = ev_data['c_rate']
print(len(c_rate))
wait_time, gun_power, car_gun,charging_time = simulate_charging(ev_data)
# 1、模型相关参数
C = [] # 电价数组
C_q = 1 # 暂定电价
a = 1
M=10000 # 等待时间惩罚系数
Q = len(ev_data) # 统计充电车数
Delta_t = 1 # 以1分钟为一个时间段
DC_Mod = 70 # 直流模块个数,同时决定了整个充电站可以提供给EV充电的最大出力
Charge_gun = 5 # 充电枪个数, 要与前面获取功率函数中的充电枪数对齐（GunPower文件中的num_gun）
Times = 100  # 统计时间段
wait_time_read = []
gun_power_read = []
car_gun_read = []
charging_time_read = []
for i in range(Q):
    wait_time_read.append(int(wait_time.iloc[0, i]))
    car_gun_read.append(int(car_gun.iloc[0, i]))
    charging_time_read.append(int(charging_time.iloc[0, i]))
print(wait_time_read)
print(car_gun_read)
print(charging_time_read)
print(start_time.dtypes)
charging_time_df = pd.DataFrame(charging_time_read)
prices = calculate_minute_prices(ev_data, charging_time_read)
time_periods = [
    ('00:00:00', '08:00:00', 0.6244),  # 谷时电价
    ('08:00:00', '11:00:00', 0.9624),  # 峰时电价
    ('11:00:00', '13:00:00', 0.6244),  # 谷时电价
    ('13:00:00', '17:00:00', 0.9624),  # 峰时电价
    ('17:00:00', '22:30:00', 0.9132),  # 平时电价
    ('22:30:00', '23:59:59', 0.6244)   # 谷时电价
]

# 为每个枪创建单独的DataFrame
gun_dfs = {}
for gun_num in gun_power.columns:
    gun_dfs[gun_num] = pd.DataFrame({
        'time_step': gun_power.index,
        'power': gun_power[gun_num]
    })
# 获取数据案例
'''#获取枪1在time_step=2的功率
gun_1_power_at_2 = gun_dfs[1].loc[2, 'power'] 

# 获取枪2的所有功率数据（转为列表）
gun_2_power_list = gun_dfs[2]['power'].tolist()  
'''
gun_0_power_list = gun_dfs[0]['power'].tolist()
gun_1_power_list = gun_dfs[1]['power'].tolist()
gun_2_power_list = gun_dfs[2]['power'].tolist()
print(gun_0_power_list)
print(gun_1_power_list)
print(gun_2_power_list)

# 建立Y的二维数组
Y= np.zeros((Charge_gun, Q), dtype=int)
for i in range(Q):
    Y[car_gun_read[i], i] = 1
print(Y)
column_sums = Y.sum(axis=0)
Y_column = (column_sums == 1)
if np.all(Y_column):
    print("所有列的和均为 1")
else:
    print("存在列的和不为 1")

# 优化模型
model = gp.Model("User_Cost_Opt")
# 2、定义数学模型变量
# 直流模块与充电枪头之间连线之间的功率，为本模型中的核心决策变量
P_ch = model.addVars(
    [(d, g, t)
     for d in range(DC_Mod)
     for g in range(Charge_gun)
     for t in range(Times)],
    vtype=GRB.CONTINUOUS,
    ub=60,
    lb=0,
    name="P_ch"
)
# 中间变量 P_ch_g[g,t] = sum_d P_ch[d,g,t]
P_ch_g = model.addVars(
    [(g, t) for g in range(Charge_gun)
            for t in range(Times)],
    ub=1000,
    lb=0,
    name="P_ch_g"
)
# 直流模块到充电枪中间的矩阵开关二元变量
Z = model.addVars(
    [(d, g, t)
     for d in range(DC_Mod)
     for g in range(Charge_gun)
     for t in range(Times)
    ],
    vtype=GRB.BINARY,
    name="Z"
)

# 电动汽车充电功率统计
P_car = model.addVars(
    [(q, t) for q in range(Q)
            for t in range(wait_time_read[q],wait_time_read[q]+charging_time_read[q])],
    ub=1000,
    lb=0,
    name="P_car"
)
# 等待时间相关变量
W_car = model.addVars(Q,name="W_car")
S_car = model.addVars(Q,name="S_car")
E_car = model.addVars(Q,name="E_car")
Delta_e = model.addVars(Q, ub = 1, lb =-1, name="Delta_e")
# 判断车辆是否达到充电需求变量
theta = model.addVars(
    [(q, t) for q in range(Q)
     for t in range(Times)],
    name="theta")
# 定义等式约束中的一个松弛变量
# 定义辅助变量
aux_var = model.addVars([(d, g, t)
                        for d in range(DC_Mod)
                        for g in range(Charge_gun)
                        for t in range(Times)
                        ],
                        ub=4500,
                        lb=0,
                      vtype=GRB.CONTINUOUS, name="aux_PZ")

# 添加约束
# 线性化乘积约束
for d in range(DC_Mod):
    for g in range(Charge_gun):
        for t in range(Times):
            model.addConstr(
                aux_var[d, g, t] == P_ch[d, g, t] * Z[d, g, t],
                name="Line_arization"
            )

# 主功率求和约束
for g in range(Charge_gun):
    for t in range(Times):
        model.addConstr(
            P_ch_g[g, t] == gp.quicksum(aux_var[d, g, t] for d in range(DC_Mod)),
             name="intermediate_g{g}_t{t}"
        )

# 电动汽车端充电功率变量
# for q in range(Q):
#     g = np.where(Y[:, q] == 1)[0][0]
#     for t in range(wait_time_read[q],wait_time_read[q]+59):
#         model.addConstr(
#             P_car[q, t] ==Y[g, q] * P_ch_g[g, t],
#             name="Power_Car"
#         )
for q in range(Q):
    g = np.where(Y[:, q] == 1)[0][0]
    for t in range(wait_time_read[q],wait_time_read[q]+charging_time_read[q]):
        model.addConstr(P_car[q, t] <= Y[g, q] * M)
        model.addConstr(P_car[q, t] <= P_ch_g[g, t])
        model.addConstr(P_car[q, t] >= P_ch_g[g, t] - (1 - Y[g, q]) * M)

# Z变量0-1矩阵约束1
for d in range(DC_Mod):
    for t in range(Times):
        model.addConstr(
            gp.quicksum(Z[d, g, t] for g in range(Charge_gun)) == 1,
            name=f"Single_Assignment_d{d}_t{t}"
        )

# 新等式约束，充电量加入一个松弛度，功率采用车端功率变量
for q in range(Q):
    volume = ev_data['vol'][q]
    model.addConstr(
        gp.quicksum(P_car[q, t] * Delta_t / 60 for t in range(wait_time_read[q],wait_time_read[q]+charging_time_read[q])) == (end_soc[q] - start_soc[q]) * cap[q] /100
    )

for g in range(Charge_gun):
    p_max_g = gun_dfs[g]['power'].tolist()  # 先获取 p_max_g 列表
    max_t = len(p_max_g)  # 获取 p_max_g 的长度
    for t in range(Times):
        if t >= max_t:  # 如果 t 超出 p_max_g 的大小，跳出循环
            break
        model.addConstr(
            P_ch_g[g, t] <= p_max_g[t]
        )
        model.addConstr(
            P_ch_g[g, t] >= 0,  # P_min 设为 0
        )

# 充电功率连续约束（从车端功率变量出发）
for q in range(Q):
    for t in range(wait_time_read[q]+1,wait_time_read[q]+charging_time_read[q]):
        model.addConstr(
            P_car[q, t-1]>=P_car[q, t]
        )

# 目标函数
# model.setObjective(
#     gp.quicksum(C_q * P_car[q, t] / 60 + M * wait_time_read[q]
#                 for q in range(Q)
#                 for t in range(Times)),
#     GRB.MINIMIZE
# )
model.setObjective(
    gp.quicksum(prices[q][t-wait_time_read[q]] * P_car[q, t] / 60
                for q in range(Q)
                for t in range(wait_time_read[q],wait_time_read[q]+charging_time_read[q])),
    GRB.MINIMIZE
)

model.optimize()

# 在模型优化完成后添加以下代码（接在 model.optimize() 之后）



if model.status == GRB.OPTIMAL:
    print(f"优化成功！目标函数值: {model.objVal}")
    model.write('solution.sol')  # 保存解
    model.write('model.lp')  # 保存模型
    # ========== 准备二维表格数据 ==========
    # 1. P_ch_g 二维表格（枪×时间）
    p_ch_g_2d = {}
    for g in range(Charge_gun):
        p_ch_g_2d[f'Gun_{g}'] = [P_ch_g[g, t].X for t in range(Times)]

    df_p_ch_g = pd.DataFrame(p_ch_g_2d, index=[f't_{t}' for t in range(Times)])

    # 2. P_car 二维表格（车×时间）
    p_car_2d = {}
    max_time = max(wait_time_read[q] + charging_time_read[q] for q in range(Q))  # 先计算最大时间

    for q in range(Q):
        # 获取该车辆的充电时间段
        start = wait_time_read[q]
        end = start + charging_time_read[q]

        # 提取有效充电功率数据
        valid_power = [P_car[q, t].X for t in range(start, end)]

        # 填充不足部分为0（而不是NaN）
        if len(valid_power) < max_time:
            valid_power += [0] * (max_time - len(valid_power))

        p_car_2d[f'Car_{q}'] = valid_power

    # 创建DataFrame（自动对齐长度，因为已经填充过0）
    df_p_car = pd.DataFrame(
        p_car_2d,
        index=[f't_{t}' for t in range(max_time)]
    )

    # ========== 其他数据保持原格式 ==========
    other_results = {
        'Objective': [model.objVal],
        'P_ch': [],
        'Z': [],
        'Y': []
    }

    # 收集 P_ch 结果（保持原始三维结构）
    for d in range(DC_Mod):
        for g in range(Charge_gun):
            for t in range(Times):
                other_results['P_ch'].append({
                    'Module': d,
                    'Gun': g,
                    'Time': t,
                    'Power': P_ch[d, g, t].X
                })

    # 收集 Z 和 Y 结果（保持原始三维结构）
    for d in range(DC_Mod):
        for g in range(Charge_gun):
            for t in range(Times):
                other_results['Z'].append({
                    'Module': d,
                    'Gun': g,
                    'Time': t,
                    'Value': Z[d, g, t].X
                })

    # ========== 写入Excel文件 ==========
    with pd.ExcelWriter('10车排队_results_4_分时电价.xlsx') as writer:
        # 写入目标函数值
        pd.DataFrame(other_results['Objective'], columns=['Objective Value']).to_excel(
            writer, sheet_name='Objective', index=False)

        # 写入二维表格
        df_p_ch_g.to_excel(writer, sheet_name='P_ch_g_2D')
        df_p_car.to_excel(writer, sheet_name='P_car_2D')

        # 写入其他变量（原始格式）
        pd.DataFrame(other_results['P_ch']).to_excel(
            writer, sheet_name='P_ch_3D', index=False)
        pd.DataFrame(other_results['Z']).to_excel(
            writer, sheet_name='Z_3D', index=False)


    print("结果已保存")

else:
    model.computeIIS()  # 计算不可行冲突集
    model.write("model.ilp")  # 保存到文件
    print("不可行约束已保存到 model.ilp")
    print("优化未找到可行解！状态码:", model.status)
