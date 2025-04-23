import pandas as pd
import numpy as np
import gurobipy as gp
from gurobipy import GRB
# from power-soc import get_charging_parameters

def get_charging_parameters(soc, battery_type):
    pass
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
    }

    # 1. 检查电池类型有效性
    if battery_type not in battery_data:
        raise ValueError(f"无效电池类型 {battery_type}，可选型号: {list(battery_data.keys())}")

    # 2. 提取对应数据
    data = battery_data[battery_type]
    '''c = np.array(data['c'])
    a = np.array(data['a'])
    b = np.array(data['b'])

    # 3. 输入有效性检查
    if np.min(c) < 0 or np.max(c) > 1:
        raise ValueError("SOC值范围必须为0~1")
    soc_clamped = np.clip(soc, 0.0, 1.0)

    # 4. 线性插值计算
    power = np.interp(soc_clamped, c, a)
    time = np.interp(soc_clamped, c, b)'''
    c = data['c']
    a = data['a']
    power_var = model.addVar(lb=0, name=f"power_{battery_type}")
    if not isinstance(soc, gp.Var):
        raise TypeError("soc 必须是 Gurobi 变量，不能是表达式或数值")
    model.addGenConstrPWL(soc, power_var, c, a)
    '''# 创建充电功率和时间变量
    power = model.addVar(lb=0, name=f"power_{battery_type}")
    time = model.addVar(lb=0, name=f"time_{battery_type}")

    # 添加分段线性约束（替代np.interp）
    model.addGenConstrPWL(soc, power, c, a)  # 功率-SOC关系
    #model.addGenConstrPWL(soc, time, c, b)  # 时间-SOC关系'''

    #return round(power, 2)
    return power_var


# 获取电车数据
ev_data = pd.read_excel('ev_data.xlsx')
ev_data['TR_NO'] = list(range(len(ev_data)))
ev_data.index = list(range(len(ev_data)))
#print(ev_data['start_SOC'])
# 新读取的文件数据应该包括车辆的初始SOC，入网时间，离网时间，车辆电池类别，电池容量

# 缺少电价数据

# 设置模型中的一些参数
p_l_g_t = []  # 直流模块与充电枪头之间连线之间的功率，为本模型中的核心决策变量
p_ev_t = []  # 电动汽车的实际充电功率
E_ev_t = []
C = 1.25
Delta_t = 1


DC_Mod = 15
Charge_gun = 15
Times = 15

model = gp.Model("User_Cost_Opt")

# 定义优化模型中的变量
# 直流模块与充电枪头之间连线之间的功率，为本模型中的核心决策变量
P_ch = model.addVars(
    [(t, d, g) for t in range(1, Times + 1)
     for d in range(1, DC_Mod + 1)
     for g in range(1, Charge_gun + 1)],
    vtype=GRB.CONTINUOUS,
    ub=100,
    lb=0,
    name="P_ch"
)
# 中间变量 P_ch_g[g,t] = sum_d P_ch[d,g,t]
P_ch_g = model.addVars(
    [(g, t) for g in range(1, Charge_gun+1)
            for t in range(1, DC_Mod+1)],
    ub=400,
    lb=0,
    name="P_ch_g"
)
Z = model.addVars(
    [(t, d, g) for t in range(1, Times + 1)
     for d in range(1, DC_Mod + 1)
     for g in range(1, Charge_gun + 1)
    ],
    vtype=GRB.BINARY,
    name="Z"
)
# 约束中的二元变量
phi = model.addVars(
    range(1, Times + 1),
    vtype=GRB.BINARY,
    name="phi"
)
'''# 定义辅助变量
aux_var = model.addVars(
    [(t,d,g) for t in range(1, Times + 1)
     for d in range(1, DC_Mod + 1)
     for g in range(1, Charge_gun + 1)
     ],
     vtype=GRB.CONTINUOUS, name="aux_PZ")

soc_current = model.addVar(lb=0.0, ub=1.0, name="soc")
# 添加约束
# 约束1: 中间变量定义 P_ch_g[g,t] = sum_d P_ch[d,g,t]
for g in range(1, Charge_gun+1):
    for t in range(1, Times+1):
        model.addConstr(
            P_ch_g[g,t] == gp.quicksum(P_ch[d,g,t] for d in range(1, DC_Mod+1)),
            name=f"intermediate_g{g}_t{t}"
        )
# 线性化乘积约束
for d in range(1, DC_Mod + 1):
    for t in range(1, Times + 1):
        for g in range(1, Charge_gun + 1):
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
        )'''
for g in range(1, Charge_gun+1):
    for t in range(1, Times+1):
        model.addConstr(
            P_ch_g[g, t] == gp.quicksum(P_ch[d, g, t]*Z[d, g, t] for d in range(1, DC_Mod + 1)),
        )


'''# 约束1，中间变量求和
for g in range(1, Charge_gun+1):
    for t in range(1, Times+1):
        model.addConstr(
            P_ch_g[g, t] == gp.quicksum(P_ch[d, g, t] for d in range(1, DC_Mod + 1)),
            name=f"intermediate_g{g}_t{t}"
        )'''
# Z变量0-1矩阵约束1
for d in range(1,DC_Mod + 1):
    for t in range(1, Times + 1):
        model.addConstr(
            gp.quicksum(Z[d,g,t] for g in range(1,Charge_gun)) <= 1,
            name=f"Single_Assignment_d{d}_t{t}"
        )
'''# Z变量的总和约束
for t in range(1,Times+1):
    model.addConstr(
        gp.quicksum(Z[d,g,t]
                   for d in range(1,DC_Mod + 1)
                   for g in range(1,Charge_gun)) <= DC_Mod,
        name=f"Total_Devices_t{t}"
    )'''
# 约束2，需要结合获取的数据
for tr in range(len(ev_data.index)):
    volume = ev_data['vol'][tr]  # 总充电量
    Soc = ev_data['start_SOC'][tr] # 获取初始SOC
    C_ev = ev_data['cap'][tr] # 获取电池容量
    # 确保在15分钟内充入的电量要小于等于计划充入的电量
    '''for g in range(1,Charge_gun+1):
        model.addConstr(
            gp.quicksum(P_ch_g[g,t] for t in range(1, Times+1))/60 <= volume
        )'''
    model.addConstr(
        gp.quicksum(P_ch_g[tr, t] for t in range(1, Times + 1)) / 60 <= volume
    )



# 约束3: 功率上下限与phi关联
'''for tr in range(len(ev_data.index)):
    SOC = ev_data['start_SOC'][tr]
    type_ev = ev_data['type'][tr]
    C_cap = ev_data['cap'][tr]
    for g in range(1, Charge_gun+1):
        for t in range(1, Times+1):
            soc_prev = SOC # 初始SOC
            #soc_prev = ev_data['start_SOC'][tr]
            # 动态计算当前SOC
            #soc_current = soc_prev + (P_ch_g[g, t] * Delta_t) / 60 / C_cap
            model.addConstr(
                soc_current == soc_prev + (P_ch_g[g, t] * Delta_t) / 60 / C_cap,
                name=f"soc_dynamic_{g}_{t}"
            )
            #P_max = get_charging_parameters(soc_current,type_ev)
            P_max = {g: get_charging_parameters(soc_current, type_ev)}  # 存储各组的最大充电功率
            print(P_max)
            P_min = 0 # 暂时设定
            model.addConstr(
                P_ch_g[g,t] <= phi[t] * P_max[g-1],
                name=f"upper_bound_g{g}_t{t}"
            )
            model.addConstr(
                P_ch_g[g,t] >= phi[t] * P_min,
                name=f"lower_bound_g{g}_t{t}"
            )'''
# 定义 SOC 变量（按车辆、充电枪和时间步）
soc = {}
for tr in range(len(ev_data.index)):
    soc[tr] = {}
    for g in range(1, Charge_gun + 1):
        soc[tr][g] = {}
        # 初始 SOC
        soc[tr][g][0] = model.addVar(lb=0, ub=1, name=f"soc_{tr}_g{g}_t0")
        model.addConstr(soc[tr][g][0] == ev_data['start_SOC'][tr])  # 初始值约束

# 定义 P_max 字典（按车辆、充电枪和时间步）
P_max = {}
for tr in range(len(ev_data.index)):
    P_max[tr] = {}
    for g in range(1, Charge_gun + 1):
        P_max[tr][g] = model.addVar(lb=0, name=f"P_max_{tr}_g{g}")

# ==================== 动态约束 ====================
for tr in range(len(ev_data.index)):
    type_ev = ev_data['type'][tr]
    C_cap = ev_data['cap'][tr]

    for g in range(1, Charge_gun + 1):
        for t in range(1, Times + 1):
            # 当前 SOC 变量
            soc_current = model.addVar(lb=0, ub=1, name=f"soc_{tr}_g{g}_t{t}")

            # 动态约束：soc_current = soc_prev + (P_ch_g * Δt) / C_cap
            model.addConstr(
                soc_current == soc[tr][g][t - 1] + (P_ch_g[g, t] * Delta_t) / 60 / C_cap,
                name=f"soc_dynamic_{tr}_g{g}_t{t}"
            )

            # 更新 soc_prev 为当前时间步的 SOC
            soc[tr][g][t] = soc_current

            # 获取充电功率上限（调用函数，传入模型和 SOC 变量）
            P_max_tr_g = get_charging_parameters(soc_current, type_ev)

            # 添加功率约束
            model.addConstr(
                P_ch_g[g, t] <= phi[t] * P_max_tr_g,
                name=f"upper_bound_{tr}_g{g}_t{t}"
            )
            model.addConstr(
                P_ch_g[g, t] >= phi[t] * 0,  # P_min 设为 0
                name=f"lower_bound_{tr}_g{g}_t{t}"
            )
# 约束4: phi递减约束 phi[t-1] >= phi[t]
for t in range(2, Times+1):
    model.addConstr(
        phi[t-1] >= phi[t],
        name=f"phi_monotonic_t{t}"
    )


# 2. 目标函数
# =========================
model.setObjective(
    #gp.quicksum(C * P_ch[d,g,t] for d,g,t in P_ch),
    gp.quicksum(C * P_ch_g[g,t] for g in range(1,Charge_gun+1)
                for t in range(1,Times+1)),
    GRB.MINIMIZE
)

model.optimize()









