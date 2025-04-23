import pandas as pd
import gurobipy as gp
import numpy as np

'''*****输入的数据包括充电开始时间、充电结束时间、初始SOC、电池类型*****'''
ev_data = pd.read_excel("ev_data_2.xlsx")
timesteps_tr = []


'''用户成本最小'''
m = gp.Model("EV_Charging_Optimization")
m.Params.LogToConsole = 0  # 禁止输出日志
P_ch = {}
y = {}



# 定义用户充电成本目标函数
def user_cost_obj(P_ch, get_price_for_timestep, model_resolution, ev_data, timesteps_tr):
    total_sum = 0
    for t in timesteps_tr:
        for tr in range(len(ev_data)):
            total_sum += P_ch[tr][t] * get_price_for_timestep(t) * model_resolution
    return total_sum
'''输出包含服务费的优化结果和直流模块与充电枪之间连线的功率大小'''

