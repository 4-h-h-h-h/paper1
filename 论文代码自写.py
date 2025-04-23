import gurobipy as gp
import pandas as pd
import pytz
import numpy as np
import datetime as dt
# 读取文件数据（输入）
ev_data = pd.read_csv('ev_sample_data.csv',index_col=0,parse_dates=['START_rounded_CET','STOP_rounded_CET_lim'])
DA_prices = pd.read_pickle('DA_prices_NL.pkl')

# 新读取的文件数据应该包括车辆的初始SOC，入网时间，车辆电池类别，电池容量

# 创建2022年的15分钟时间序列
timesteps = pd.date_range(dt.datetime(2022,1,1,tzinfo=pytz.timezone('CET')),dt.datetime(2022,12,31,23,45,tzinfo=pytz.timezone('CET')),freq='15Min')

# 计算模型所需的p_min数据
ev_data['P_MIN']=[0]*len(ev_data)
ev_data['P_MIN']=ev_data['PHASE']*6*230/1000
ev_data['P_MIN']=np.where(ev_data['P_MIN']>ev_data['P_MAX'],ev_data['P_MAX'],ev_data['P_MIN'])

ev_data['TR_NO'] = list(range(len(ev_data)))
ev_data.index = list(range(len(ev_data)))

# 设置变量
p_ch_tr = {}
E_ch_tr = {}
binary = {}
timesteps_tr = []

# 新变量
p_ch_n_t = []
E_ch_i_t = {}
T = 15 # 总时长为15min


m = gp.Model()  # 设置模型
model_resolution = 15  # 模型分辨率为15分钟
m.Params.LogToConsole = 0

#向优化器添加变量
for tr in range(len(ev_data.index)):
    plugintime = ev_data['START_rounded_CET'][tr]  #到达时间
    plugouttime = ev_data['STOP_rounded_CET_lim'][tr]  #离开时间
    volume = ev_data['VOL'][tr]  #充电量
    # 考虑的充电会话在充电站连接的所有时间步。
    '''for x in timesteps:
        if plugintime <= x < plugouttime:
            timesteps_tr.append(x)'''
    timesteps_tr = [x for x in timesteps if plugintime <= x < plugouttime]
    print(timesteps_tr)
    p_ch_tr[tr] = m.addVars(timesteps_tr)  #创建充电功率变量
    E_ch_tr[tr] = m.addVars(timesteps_tr, lb=0, ub=volume)  #创建充电能量变量，同时设置上限不超过充电需求
    binary[tr] = m.addVars(timesteps_tr, vtype=gp.GRB.BINARY)  #创建二元变量，当 EV 正在充电时值为1，否则为0。
p_ch_tot = m.addVars(timesteps)#所有时间总的功率变量

#添加等式约束
for tr in range(len(ev_data.index)):
    plugintime = ev_data['START_rounded_CET'][tr]  #到达时间
    plugouttime = ev_data['STOP_rounded_CET_lim'][tr]  #离开时间
    # 考虑的充电会话在充电站连接的所有时间步。
    for x in timesteps:
        if plugintime <= x < plugouttime:
            timesteps_tr.append(x)
    volume = ev_data['VOL'][tr]  #充电量
    m.addConstr(E_ch_tr[tr][timesteps_tr[-1]] == volume)  # 充电会话 tr 的充电需求应在其离开充电站时满足
    # 更新充电会话 tr 的总充电量
    for t in range(1, len(timesteps_tr)):
        m.addConstr(
            E_ch_tr[tr][timesteps_tr[t]] == E_ch_tr[tr][timesteps_tr[t - 1]] +
            (p_ch_tr[tr][timesteps_tr[t]]) * (model_resolution / 60)
        )
    m.addConstr(E_ch_tr[tr][timesteps_tr[0]] == (p_ch_tr[tr][timesteps_tr[0]]) * (
            model_resolution / 60))  ## 更新首个时间步的总充电量

for t in timesteps:
    transactionlist = ev_data[(t >= ev_data['START_rounded_CET']) & (
                t < ev_data['STOP_rounded_CET_lim'])]  # 在时间步 t 连接到充电站的所有充电会话。
    m.addConstr(p_ch_tot[t] == gp.quicksum(
        p_ch_tr[tr][t] for tr in transactionlist['TR_NO']))  # 时间步 t 的总充电功率等于此时间步中所有充电会话的充电功率之和。

#添加功率约束
for tr in range(len(ev_data.index)):
    plugintime = ev_data['START_rounded_CET'][tr]  # 充电会话 tr 的到达时间
    plugouttime = ev_data['STOP_rounded_CET_lim'][tr]  # 充电会话 tr 的离开时间
    # 考虑的充电会话在充电站连接的所有时间步。
    for x in timesteps:
        if plugintime <= x < plugouttime:
            timesteps_tr.append(x)
    p_min = ev_data['P_MIN'][tr]  #最小充电功率
    p_max = ev_data['P_MAX'][tr]  #最大充电功率
    m.addConstr(p_ch_tr[tr][timesteps_tr[0]] >= 0)  # 每个 EV 充电会话到达后的第一个时间步中，不考虑最小充电功率，以避免模型不可行性。
    # 约束1：充电功率下限（仅在充电时生效）
    for t in range(1, len(timesteps_tr)):
        m.addConstr(
            p_ch_tr[tr][timesteps_tr[t]] >= p_min * binary[tr][timesteps_tr[t]],
            name=f"min_power_{tr}_t{t}"
        )
        # 如果 binary=1 → p_ch_tr ≥ p_min；如果 binary=0 → p_ch_tr ≥ 0（需配合其他约束保证 p_ch_tr=0）

    # 约束2：充电功率上限（覆盖所有时间点）
    for t in range(0, len(timesteps_tr)):  # 从 t=0 开始
        m.addConstr(
            p_ch_tr[tr][timesteps_tr[t]] <= p_max * binary[tr][timesteps_tr[t]],
            name=f"max_power_{tr}_t{t}"
        )
        # 如果 binary=1 → p_ch_tr ≤ p_max；如果 binary=0 → p_ch_tr ≤ 0（即强制 p_ch_tr=0）

    # 约束3：充电状态不可逆（一旦停止充电，不能重新开始）
    for t in range(1, len(timesteps_tr)):
        m.addConstr(
            binary[tr][timesteps_tr[t]] <= binary[tr][timesteps_tr[t - 1]],
            name=f"non_restart_{tr}_t{t}"
        )
        # binary[t] ≤ binary[t-1] → 若 binary[t-1]=0，则 binary[t]=0；若 binary[t-1]=1，binary[t] 可为 0 或 1

#用户成本最小目标函数
obj = gp.quicksum((p_ch_tot[t] * DA_prices.loc[
    t - dt.timedelta(minutes=t.minute), 'Day-ahead price [EUR/MWh]'] / 1000 * (model_resolution / 60)) for t
                  in timesteps)

#



