import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
import math
from power import get_charging_parameters
from GunPowerData import simulate_charging


ev_data = pd.read_excel('ev_data_test1.xlsx')
ev_data['TR_NO'] = list(range(len(ev_data)))
ev_data.index = list(range(len(ev_data)))
wait_time, gun_power = simulate_charging(ev_data)



# 场站配置参数
C = []
P_in = []
C_q = 0.8
a = 1
M=10000
Q = len(ev_data)
Delta_t = 1  #单位时间
DC_Mod = 30  #直流模块个数
Charge_gun = 22  #充电枪头个数
Times = 30  #统计的充电时长
E_total = []
print(E_total)

time_periods = [
    ('2020-11-17 00:00:00', '2020-11-17 08:00:00', 0.6244),  # 谷时电价
    ('2020-11-17 08:00:00', '2020-11-17 11:00:00', 0.9624),  # 峰时电价
    ('2020-11-17 11:00:00', '2020-11-17 13:00:00', 0.6244),  # 谷时电价
    ('2020-11-17 13:00:00', '2020-11-17 17:00:00', 0.9624),  # 峰时电价
    ('2020-11-17 17:00:00', '2020-11-17 22:30:00', 0.9132),  # 平时电价
    ('2020-11-17 22:30:00', '2020-11-17 23:59:59', 0.6244)   # 谷时电价
]

model = gp.Model("User_Cost_Opt")

# 1. 定义优化模型中的变量
# 直流模块与充电枪头之间连线之间的功率，为本模型中的核心决策变量
P_ch = model.addVars(
    [(d, g, t)
     for d in range(1, DC_Mod + 1)
     for g in range(1, Charge_gun + 1)
     for t in range(1, Times + 1)],
    vtype=GRB.CONTINUOUS,
    ub=60,
    lb=0,
    name="P_ch"
)
# 中间变量 P_ch_g[g,t] = sum_d P_ch[d,g,t]
P_ch_g = model.addVars(
    [(g, t) for g in range(1, Charge_gun+1)
            for t in range(1, Times+1)],
    ub=450,
    lb=0,
    name="P_ch_g"
)
# 直流模块到充电枪中间的矩阵开关二元变量
Z = model.addVars(
    [(d, g, t)
     for d in range(1, DC_Mod + 1)
     for g in range(1, Charge_gun + 1)
     for t in range(1, Times + 1)
    ],
    vtype=GRB.BINARY,
    name="Z"
)
# 定义辅助变量
aux_var = model.addVars([(d, g, t)
                        for d in range(1, DC_Mod + 1)
                        for g in range(1, Charge_gun + 1)
                        for t in range(1, Times + 1)
                        ],
                        ub=4500,
                        lb=0,
                      vtype=GRB.CONTINUOUS, name="aux_PZ")
# 等待时间
W_car = model.addVars(Q,name="W_car")

# 2. 约束条件
# 线性化乘积约束
for d in range(1, DC_Mod + 1):
    for g in range(1, Charge_gun + 1):
        for t in range(1, Times + 1):
            model.addConstr(
                aux_var[d, g, t] == P_ch[d, g, t] * Z[d, g, t],
                name="Line_arization"
            )
# 主功率求和约束
for g in range(1, Charge_gun+1):
    for t in range(1, Times+1):
        model.addConstr(
            P_ch_g[g, t] == gp.quicksum(aux_var[d, g, t] for d in range(1, DC_Mod+1)),
             name="intermediate_g{g}_t{t}"
        )
# Z变量0-1矩阵约束1
for d in range(1,DC_Mod + 1):
    for t in range(1, Times + 1):
        model.addConstr(
            gp.quicksum(Z[d,g,t] for g in range(1,Charge_gun+1)) == 1,
            name=f"Single_Assignment_d{d}_t{t}"
        )
# # 能量需求等式约束
# k = 1
# for t in range(0,Times+1):
#     P_in = gun_power[t]
#     if k == 1:
#
#     # E_total = E_total + sum(P_in) * Delta_t/60
#     print(E_total)
# for tr in range(len(ev_data.index)):
#     volume = ev_data['vol'][tr]  # 总充电量
#     model.addConstr(
#         gp.quicksum( P_ch_g[tr+1, t]
#                      for t in range(1, Times + 1)
#                      for g in range(1,Charge_gun+1)
#                      ) * Delta_t / 60 == volume
#     )

# 充电功率连续约束
# for tr in range(len(ev_data.index)):
#     for t in range(2, Times + 1):
#         model.addConstr(
#             P_ch_g[tr + 1, t - 1] >= P_ch_g[tr + 1, t],
#             name=f"regular_charge_{tr}_t{t}"
#         )
for g in range(1,Charge_gun+1):
    for t in range(2,Times+1):
        model.addConstr(
                     P_ch_g[g , t - 1] >= P_ch_g[g, t],
                     name=f"regular_charge_{g}_t{t}"
                 )
# 输入功率约束
for t in range(1,Times+1):
    P_in = gun_power[t]
    print(P_in)
    model.addConstr(
        P_ch_g[g, t]<=P_in[g]
    )
    model.addConstr(
        P_ch_g[g, t] >= 0
    )

# 3. 目标函数
# =========================
for tr in range(len(ev_data.index)):
    start_time = ev_data['start_time'][tr]
    for start, end, price in time_periods:
        if start <= start_time <= end:
            C.append(price)
for q in range(1, Q + 1):
    model.setObjective(
        gp.quicksum(C[g-1] * P_ch_g[g,t] /60 + C_q * W_car[q-1]
                    for g in range(1,Charge_gun+1)
                    for t in range(1,Times+1)),
        GRB.MINIMIZE
    )

model.optimize()

# 4. 结果输出

