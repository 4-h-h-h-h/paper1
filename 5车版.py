import pandas as pd
import numpy as np
import gurobipy as gp
from gurobipy import GRB



# from power-soc import get_charging_parameters

def get_charging_parameters(soc, battery_type):
    # pass
    """
    根据电池类型和SOC获取充电参数（多数据集扩展版）

    参数：
        soc : float - 电池荷电状态 (0.0~1.0)
        battery_type : int - 电池型号 (可选1,2,3，默认为1)

    返回：
        power : float - 最大充电功率 (kW)
        time : float - 对应充电时间 (小时)
    """
    # 多组电池数据定义（示例数据，需按实际数据替换）
    battery_data = {
        1: {  # 100kWh/8C电池
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [800, 800, 800, 800, 800, 800, 800, 700, 700, 700, 660, 620, 600, 560,500, 400, 260, 160, 120, 60, 0],
            'b': [0, 0.375, 0.75, 1.125, 1.5, 1.875, 2.25, 2.625, 3.053571, 3.482143,
                  3.910714, 4.365260, 4.849131, 5.349131, 5.884845, 6.484845,
                  7.234845, 8.388691, 10.263691, 12.763691, 17.763691]
        },
        2: {  # 120kWh/2C电池
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [252, 252, 252, 252, 252, 252, 252, 252, 228, 192, 180, 168, 156, 144, 132, 120, 84, 60, 24, 24, 0],
            'b': [0, 1.428571429, 2.857142857, 4.285714286, 5.714285714, 7.142857143, 8.571428571, 10, 11.42857143,
                  13.0075188, 14.8825188, 16.8825188, 19.02537594, 21.33306825, 23.83306825,
                  26.56034097, 29.56034097, 33.84605526, 39.84605526, 54.84605526, 69.84605526]
        },
        3: {  # 300kWh/2C电池
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [630, 630, 630, 630, 630, 630, 630, 630, 570, 480, 450, 420, 390, 360, 330, 300, 210, 150, 60, 60, 0],
            'b': [0, 1.428571429, 2.857142857, 4.285714286, 5.714285714, 7.142857143, 8.571428571, 10, 11.42857143,
                  13.0075188, 14.8825188, 16.8825188, 19.02537594, 21.33306825, 23.83306825, 26.56034097,
                  29.56034097, 33.84605526, 39.84605526, 54.84605526, 69.84605526]
        },
        4: {  # 500kWh/2C电池
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [1050, 1050, 1050, 1050, 1050, 1050, 1050, 1050, 950, 800, 750, 700, 650, 600, 550, 500, 350, 250, 100, 100, 0],
            'b': [0, 1.428571429, 2.857142857, 4.285714286, 5.714285714, 7.142857143, 8.571428571, 10, 11.42857143,
                  13.0075188, 14.8825188, 16.8825188, 19.02537594, 21.33306825, 23.83306825, 26.56034097,
                  29.56034097, 33.84605526, 39.84605526, 54.84605526, 69.84605526]
        },
        5: {  # 100kWh/6C电池
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [600, 600, 600, 600, 600, 600, 600, 525, 525, 525, 495, 465, 450, 420, 375, 300, 195, 120, 90, 45, 0],
            'b': [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4.071428571, 4.642857143, 5.214285714, 5.82034632,
                  6.465507611, 7.132174277, 7.846459992, 8.646459992, 9.646459992,
                  11.18492153, 13.68492153, 17.01825486, 23.68492153]
        },
                6: {  # 60kWh/2C
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [126, 126, 126, 126, 126, 126, 126, 126, 114, 96, 90, 84, 78, 72, 66, 60, 42, 30, 12, 12, 0],
            'b': [0, 1.428571429, 2.857142857, 4.285714286, 5.714285714, 7.142857143, 8.571428571, 10, 11.42857143,
                  13.0075188, 14.8825188, 16.8825188, 19.02537594, 21.33306825, 23.83306825, 26.56034097,
                  29.56034097, 33.84605526, 39.84605526, 54.84605526, 69.84605526]
        },
        7: {  # 60kWh/4C
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [240, 240, 240, 240, 240, 240, 240, 210, 210, 210, 198, 186, 180, 168, 150, 120, 78, 48, 36, 18, 0],
            'b': [0, 0.75, 1.5, 2.25, 3, 3.75, 4.5, 5.25, 6.107142857, 6.964285714, 7.821428571, 8.730519481,
                  9.698261416,
                  10.69826142, 11.76968999, 12.96968999, 14.46968999, 16.7773823, 20.5273823, 25.5273823, 35.5273823]
        },
        8: {  # 60kWh/6C
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [360, 360, 360, 360, 360, 360, 360, 315, 315, 315, 297, 279, 270, 252, 225, 180, 117, 72, 54, 27, 0],
            'b': [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4.071428571, 4.642857143, 5.214285714, 5.82034632,
                  6.465507611, 7.132174277, 7.846459992, 8.646459992, 9.646459992,
                  11.18492153, 13.68492153, 17.01825486, 23.68492153]
        },
        9: {  # 100kWh/2C
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [210, 210, 210, 210, 210, 210, 210, 210, 190, 160, 150, 140, 130, 120, 110, 100, 70, 50, 20, 20, 0],
            'b': [0, 1.428571429, 2.857142857, 4.285714286, 5.714285714, 7.142857143, 8.571428571, 10, 11.42857143,
                  13.0075188, 14.8825188, 16.8825188, 19.02537594, 21.33306825, 23.83306825, 26.56034097,
                  29.56034097, 33.84605526, 39.84605526, 54.84605526, 69.84605526]
        },
        10: {  # 100kWh/4C
            'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                  0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
            'a': [400, 400, 400, 400, 400, 400, 400, 350, 350, 350, 330, 310, 300, 280, 250, 200, 130, 80, 60, 30, 0],
            'b': [0, 0.75, 1.5, 2.25, 3, 3.75, 4.5, 5.25, 6.107142857, 6.964285714, 7.821428571, 8.730519481,
                  9.698261416,
                  10.69826142, 11.76968999, 12.96968999, 14.46968999, 16.7773823, 20.5273823, 25.5273823, 35.5273823]
        },
        11:{
            'c': [0, 0.5, 1.0],
            'a': [210, 210, 20],
            'b': [0, 1.428571429, 2.857142857, 4.285714286, 5.714285714, 7.142857143, 8.571428571, 10, 11.42857143,
                  13.0075188, 14.8825188, 16.8825188, 19.02537594, 21.33306825, 23.83306825, 26.56034097,
                  29.56034097, 33.84605526, 39.84605526, 54.84605526, 69.84605526]
        }
    }

    # 1. 检查电池类型有效性
    if battery_type not in battery_data:
        raise ValueError(f"无效电池类型 {battery_type}，可选型号: {list(battery_data.keys())}")

    # 2. 提取对应数据
    data = battery_data[battery_type]

    c = data['c']
    a = data['a']
    # y = [210,210,20]
    power_var = model.addVar(lb=0, name=f"power_{battery_type}")
    if not isinstance(soc, gp.Var):
        raise TypeError("soc 必须是 Gurobi 变量，不能是表达式或数值")
    model.addGenConstrPWL(soc, power_var, c, a)
    # model.addConstr(power_var>=200)

    # return c,a
    return power_var


# 获取电车数据
ev_data = pd.read_excel('ev_data1.xlsx')
ev_data['TR_NO'] = list(range(len(ev_data)))
ev_data.index = list(range(len(ev_data)))
print(ev_data['end_SOC'])
# 新读取的文件数据应该包括车辆的初始SOC，入网时间，离网时间，车辆电池类别，电池容量

# 缺少电价数据

# 设置模型中的一些参数
p_l_g_t = []  # 直流模块与充电枪头之间连线之间的功率，为本模型中的核心决策变量
p_ev_t = []  # 电动汽车的实际充电功率
E_ev_t = []
C = []
C_q = 0.8
a = 1
M=10
Q = len(ev_data)
print(Q)

Delta_t = 1
DC_Mod = 30
Charge_gun = 5
Times = 20

model = gp.Model("User_Cost_Opt")

# 定义优化模型中的变量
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
'''# 电池侧功率约束中的二元变量
phi = model.addVars(
    range(1, Times + 1),
    vtype=GRB.BINARY,
    name="phi"
)'''
# 充电枪与车相连的二元变量
Y = model.addVars(
    [(q, g, t)
    for q in range(1,Q+1)
    for g in range(1, Charge_gun + 1)
    for t in range(1, Times + 1)
     ],
    vtype=GRB.BINARY,
    name="Y"
)

# 电动汽车是否充电二元变量
X = model.addVars(
    [(q, t)
      for q in range(1, Q+1)
      for t in range(1, Times + 1)
    ],
    vtype=GRB.BINARY,
    name="X"
)

# 电动汽车充电功率变量

P_car = model.addVars(
    [(q, t) for q in range(1, Q+1)
            for t in range(1, Times+1)],
    ub=450,
    lb=0,
    name="P_car"
)

# 等待时间计算变量

# 等待时间变量
'''W_car = model.addVar([(q)
                     for q in range(1, Q+1)],
                     name="W_car")
# 开始充电时间变量
S_car = model.addVar([(q) for q in range(1,Q+1)],
                     name="S_car")'''
W_car = model.addVars(Q,name="W_car")
S_car = model.addVars(Q,name="S_car")

# 判断车辆是否达到充电需求变量
theta = model.addVars(
    [(q, t) for q in range(1, Q+1)
     for t in range(1, Times + 1)],
    name="theta")

# 定义辅助变量
aux_var = model.addVars([(d, g, t)
                        for d in range(1, DC_Mod + 1)
                        for g in range(1, Charge_gun + 1)
                        for t in range(1, Times + 1)
                        ],
                        ub=4500,
                        lb=0,
                      vtype=GRB.CONTINUOUS, name="aux_PZ")
#定义服务费变量
'''service_fee_Valley = model.addVar(
        lb=0,
        name="service_fee_Valley")
service_fee_Peak = model.addVar(
        lb=0,
        name="service_fee_Peak")
service_fee_Peacetime = model.addVar(
        lb=0,
        name="service_fee_Peacetime")'''
# 分时电价
'''time_periods = [
    ('2020-11-17 00:00:00', '2020-11-17 08:00:00', 0.2546+service_fee_Valley),  # 谷时电价
    ('2020-11-17 08:00:00', '2020-11-17 11:00:00', 0.8592+service_fee_Peak),  # 峰时电价
    ('2020-11-17 11:00:00', '2020-11-17 13:00:00', 0.2546+service_fee_Valley),  # 谷时电价
    ('2020-11-17 13:00:00', '2020-11-17 17:00:00', 0.8592+service_fee_Peak),  # 峰时电价
    ('2020-11-17 17:00:00', '2020-11-17 22:30:00', 0.6364+service_fee_Peacetime),  # 平时电价
    ('2020-11-17 22:30:00', '2020-11-17 23:59:59', 0.2546+service_fee_Valley)   # 谷时电价
]'''

time_periods = [
    ('2020-11-17 00:00:00', '2020-11-17 08:00:00', 0.6244),  # 谷时电价
    ('2020-11-17 08:00:00', '2020-11-17 11:00:00', 0.9624),  # 峰时电价
    ('2020-11-17 11:00:00', '2020-11-17 13:00:00', 0.6244),  # 谷时电价
    ('2020-11-17 13:00:00', '2020-11-17 17:00:00', 0.9624),  # 峰时电价
    ('2020-11-17 17:00:00', '2020-11-17 22:30:00', 0.9132),  # 平时电价
    ('2020-11-17 22:30:00', '2020-11-17 23:59:59', 0.6244)   # 谷时电价
]

# 添加约束
# 线性化乘积约束
for d in range(1, DC_Mod + 1):
    for g in range(1, Charge_gun + 1):
        for t in range(1, Times + 1):
            model.addConstr(
                aux_var[d, g, t] == P_ch[d, g, t] * Z[d, g, t],
                name="Line_arization"
            )

# 电动汽车端充电功率变量
for q in range(1, Q+1):
    for t in range(1, Times + 1):
        model.addConstr(
            P_car[q, t] ==gp.quicksum(Y[q, g, t] * P_ch_g[g, t] for g in range(1, Charge_gun+1)),
            name="Power_Car"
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

# 约束，需要结合获取的数据
for tr in range(len(ev_data.index)):
    volume = ev_data['vol'][tr]  # 总充电量
    model.addConstr(
        gp.quicksum(Y[tr+1, g, t] * P_ch_g[tr+1, t]  for t in range(1, Times + 1) for g in range(1,Charge_gun+1)) * Delta_t / 60 == volume
    )
    # 确保在15分钟内充入的电量要小于等于计划充入的电量

# 当满足充电需求之后释放Y为0
# model.addConstrs(
#     (Y[q, g, t] >= Y[q, g, t-1] - (theta[q, t]-theta[q,t-1])
#      for q in range(1, Q+1)
#      for g in range(1,Charge_gun)
#      for t in range(2, Times + 1) ),
#     name="Y_theta_relation"
# )
for q in range(1, Q+1):
    for t in range(1, Times + 1):
        for g in range(1, Charge_gun):
            model.addConstr(
                Y[q, g, t] <= 1 - theta[q, t]
            )
# 约束: 功率上下限与phi关联

# 定义 SOC 变量（按车辆、充电枪和时间步）
# soc = {}
soc = model.addVars(Q,Times+1,lb=0, ub=1, name="soc")
soc_end = model.addVars(Q,Times+1,lb=0, ub=1, name="soc_end")
for tr in range(len(ev_data.index)):
    # soc[tr] = {}
    # 初始 SOC（时间步 t=0）
    # soc[tr][0] = model.addVar(lb=0, ub=1, name=f"soc_{tr}_t0")
    model.addConstr(soc[tr,0] == ev_data['start_SOC'][tr])  # 初始值约束
    model.addConstr(soc_end[tr,0] == ev_data['end_SOC'][tr])
print(soc_end)
# 定义 P_max 字典（按车辆、充电枪和时间步）
P_max = {}
for tr in range(len(ev_data.index)):
    P_max[tr] = {}
    P_max[tr] = model.addVar(lb=0, name=f"P_max_{tr}")

# ==================== 动态约束 ====================
for tr in range(len(ev_data.index)):
    type_ev = ev_data['type'][tr]
    C_cap = ev_data['cap'][tr]

    for t in range(1, Times + 1):
        # 当前 SOC 变量
        # soc[tr][t] = model.addVar(lb=0, ub=1, name=f"soc_{tr}_t{t}")
        # 动态约束：soc_current = soc_prev + (P_ch_g * Δt) / C_cap
        model.addConstr(
            soc[tr,t] == soc[tr,t - 1] + (P_ch_g[tr+1, t] * Delta_t) / 60 / C_cap,
            name=f"soc_dynamic_{tr}_t{t}"
        )
        # 利用大M法，通过判断是否满足soc充电需求对theta的0-1取值进行确定
        model.addConstr(
            soc[tr,t] >= soc_end[tr,t] - M*(1-theta[tr+1,t])
        )
        model.addConstr(
            soc[tr,t] <= soc_end[tr,t] + M*theta[tr+1,t]
        )

        p_max_tr_g = get_charging_parameters(soc[tr,t],type_ev)
        # 更新 soc_prev 为当前时间步的 SOC
        # soc[tr][t] = soc_current

        # 获取充电功率上限（调用函数，传入模型和 SOC 变量）
        # c,a= get_charging_parameters(type_ev)
        # power_var = model.addVar(lb=0, name=f"power_var")
        # if not isinstance(soc[tr,t], gp.Var):
        #     raise TypeError("soc 必须是 Gurobi 变量，不能是表达式或数值")
        # model.addGenConstrPWL(soc[tr,t], power_var, c, a)
        # # model.addConstr(power_var >= 200)
        # 添加功率约束
        model.addConstr(
            P_ch_g[tr+1, t] <= p_max_tr_g,
            name=f"upper_bound_{tr}_t{t}"
        )
        model.addConstr(
            P_ch_g[tr+1, t] >= 0,  # P_min 设为 0
            name=f"lower_bound_{tr}_t{t}"
        )

# for q in range(1, Q+1):
#     for t in range(1, Times + 1):
#         for g in range(1, Charge_gun):
#             model.addConstr(
#                 Y[q, g, t] <= 1 - theta[q, t]
#             )
# 充电功率连续约束
for tr in range(len(ev_data.index)):
    for t in range(2, Times + 1):
        model.addConstr(
            P_ch_g[tr + 1, t - 1] >= P_ch_g[tr + 1, t],
            name=f"regular_charge_{tr}_t{t}"
        )

# 从充电枪角度关于Y的约束
for t in range(1, Times + 1):
    for g in range(1,Charge_gun):
        model.addConstr(
            gp.quicksum(Y[q, g, t] for q in range(1, Q + 1)) <= 1,
            name=f"g{g}_t{t}"
        )
# 从电动汽车角度关于Y的约束
for t in range(1, Times + 1):
    for q in range(1, Q + 1):
        model.addConstr(
            gp.quicksum(Y[q, g, t] for g in range(1, Charge_gun + 1)) <= 1,
        )
for t in range(2, Times + 1):
    for q in range(1, Q + 1):
        for g in range(1, Charge_gun+1):
            model.addConstr(
                Y[q, g, t] >= Y[q, g, t-1] - (theta[q,t] - theta[q,t-1]),
            )

# 充电需求是否满足标签约束


# 电动汽车充电标识约束
for t in range(1, Times + 1):
    model.addConstr(
        gp.quicksum(X[q, t] for q in range(1, Q + 1)) == 1,
    )

# X变量与Y变量之间关系约束
for q in range(1,Q+1):
    for t in range(1, Times + 1):
        model.addConstr(
            gp.quicksum(Y[q, g, t] for g in range(1, Charge_gun + 1)) >= X[q, t],
        )

# 等待时间约束
# S_car变量约束

for q in range(1, Q + 1):
    p=q-1
    expr = gp.quicksum(t * X[q, t] for t in range(1, Times + 1))
    model.addConstr(S_car[p] == expr, name=f"S_{q}_Definition")
# # W_car变量约束
for q in range(1, Q + 1):
    p=q-1
    model.addConstr(
        (W_car[p]==S_car[p]-1),
        name = "wait_time"
    )
# 服务费定价约束
'''model.addConstr(
    service_fee_Valley >= 0.01,
    name="service_fee_Valley"
)
model.addConstr(
    service_fee_Valley <= 0.5,
    name="service_fee_Valley"
)
model.addConstr(
    service_fee_Peak >= 0.01,
    name="service_fee_Valley"
)
model.addConstr(
    service_fee_Peak <= 0.5,
    name="service_fee_Valley"
)
model.addConstr(
    service_fee_Peacetime >= 0.01,
    name="service_fee_Valley"
)
model.addConstr(
    service_fee_Peacetime <= 0.5,
    name="service_fee_Valley"
)'''


# 2. 目标函数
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

if model.status == gp.GRB.Status.INFEASIBLE:
    model.computeIIS()  # 计算冲突约束
    model.write("model.ilp")  # 保存到文件
    print("不可行约束已写入 model.ilp")

if model.status == gp.GRB.OPTIMAL:
    print(f"\n最优总成本: {model.ObjVal:.2f}")

    for t in range(1, Times + 1):
        # 获取变量 P_car[1, t] 的解值，并保留2位小数
        power = round(P_car[1, t].x, 2)
        print(f"时段{t}: {power}")

    # 创建DataFrame存储结果
    power_results = []

    # ==================== 充电枪总功率二维表格 ====================
    # 结构：充电枪为行，时间段为列
    gun_matrix = []
    for g in range(1, Charge_gun + 1):
        gun_row = {'充电枪': f'枪{g}'}
        for t in range(1, Times + 1):
            gun_row[f'时段{t}'] = round(P_ch_g[g, t].x, 2)
        gun_matrix.append(gun_row)
    gun_df = pd.DataFrame(gun_matrix).set_index('充电枪')

    '''print(f"谷时服务费 service_fee_Valley = {service_fee_Valley.X}")
    print(f"峰时服务费 service_fee_Peak = {service_fee_Peak.X}")
    print(f"平时服务费 service_fee_Peacetime = {service_fee_Peacetime.X}")'''

    # ==================== 设备分配二维表格 ====================
    # 结构：时间段为行，直流模块为列，充电枪为单元格内容
    allocation_matrix = {}
    for t in range(1, Times + 1):
        time_slot = f'时段{t}'
        allocation_matrix[time_slot] = {}
        for d in range(1, DC_Mod + 1):
            # 查找该模块在当前时间段分配的充电枪
            assigned_gun = next(
                (g for g in range(1, Charge_gun + 1) if Z[d, g, t].x > 0.5),
                None
            )
            allocation_matrix[time_slot][f'DC{d}'] = f'枪{assigned_gun}' if assigned_gun else '未分配'
    allocation_df = pd.DataFrame(allocation_matrix).T.fillna('未分配')

    car_power_data = []
    for t in range(1, Times + 1):
        row = {'时间段': f'时段{t}'}  # 行索引：时间
        for q in range(1, Q + 1):
            # 列名为车辆1, 车辆2, ..., 车辆Q，值为 P_car[q, t]
            row[f'车辆{q}'] = round(P_car[q, t].x, 2)  # 确保变量维度是 (q, t)
        car_power_data.append(row)
    car_df = pd.DataFrame(car_power_data).set_index('时间段')

    # 收集充电功率明细数据 (保持原样)
    for d in range(1, DC_Mod + 1):
        for g in range(1, Charge_gun + 1):
            for t in range(1, Times + 1):
                val = P_ch[d, g, t].x
                if abs(val) > 1e-6:
                    power_results.append({
                        '直流模块': f'DC{d}',
                        '充电枪': f'枪{g}',
                        '时间段': f'时段{t}',
                        '功率(kW)': round(val, 2)
                    })
    # 保存所有非零的 Y 值（q, g, t 索引 + 值）
    y_results = []

    # 遍历所有可能的 q, g, t 组合
    for q in range(1, Q + 1):
        for g in range(1, Charge_gun + 1):
            for t in range(1, Times + 1):
                val = Y[q, g, t].x  # 获取解值
                if val > 0.5:  # 过滤出 Y=1 的分配记录（二进制变量）
                    y_results.append({
                        '车辆': f'车{q}',
                        '充电枪': f'枪{g}',
                        '时间段': f'时段{t}',
                        '是否分配': 1  # 直接保存为1
                    })
    # 提取优化结果（假设模型已求解）
    # ================= 🆕 新增theta状态矩阵 =================
    theta_status = []
    for q in range(1, Q + 1):
        row = {'车辆': f'车{q}'}  # 行索引：车辆
        for t in range(1, Times + 1):
            # 获取theta值（Gurobi变量用.X，PuLP用.value()）
            val = theta[q, t].X if hasattr(theta[q, t], 'X') else theta[q, t].value()
            row[f'时段{t}'] = int(round(val))  # 强制转换为0/1整数
        theta_status.append(row)

    # 转换为二维表格（车辆×时间段）
    theta_df = pd.DataFrame(theta_status).set_index('车辆')
    # 转换为 DataFrame
    y_df = pd.DataFrame(y_results)

    # 创建Excel写入对象
    with pd.ExcelWriter('直接最大功率.xlsx') as writer:
        # 1. 充电功率明细表
        pd.DataFrame(power_results).to_excel(
            writer,
            sheet_name='功率明细',
            index=False
        )

        # 2. 充电枪总功率二维表
        gun_df.to_excel(
            writer,
            sheet_name='枪总功率',
            startrow=2
        )

        # 3. 设备分配二维表
        allocation_df.to_excel(
            writer,
            sheet_name='设备分配',
            startrow=2
        )

        # 4. 汇总信息
        summary_df = pd.DataFrame({
            '优化指标': ['总成本', '计算状态'],
            '数值': [f"{model.ObjVal:.2f}", "最优解"]
        })
        summary_df.to_excel(
            writer,
            sheet_name='汇总',
            index=False
        )
        car_df.to_excel(
            writer,
            sheet_name='车辆功率',
            startrow=0  # 从第一行开始写入
        )
        # 1. 明细表（所有 Y=1 的记录）
        y_df.to_excel(
            writer,
            sheet_name='分配明细',
            index=False
        )
        theta_df.to_excel(
            writer,
            sheet_name='Theta状态',
            startrow=2,
            float_format="%.0f"  # 二进制格式化为整数
        )
    print("结果已成功导出到'优化结果-10直流模块.xlsx'")