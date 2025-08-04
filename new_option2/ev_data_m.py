import pandas as pd
import numpy as np

# 1. 读取Excel文件（根据实际列名调整）
file_path = '123.xlsx'
df = pd.read_excel(file_path)

# 列名映射（根据实际Excel列名修改）
column_mapping = {
    '充电时间': 'start_time',  # 示例：将中文列名映射为英文
    '起始SOC': 'start_soc',
    '结束SOC': 'end_soc'
}
df = df.rename(columns=column_mapping)

# 2. 数据预处理
df['start_time'] = pd.to_datetime(df['start_time'])
df['delta_soc'] = df['end_soc'] - df['start_soc']
df['hour'] = df['start_time'].dt.hour  # 提取小时用于时段分析


# 3. 增强版智能分配规则（包含60kWh-6C）
def assign_vehicle_type(row):
    delta_soc = row['delta_soc']
    hour = row['hour']
    start_soc = row['start_soc']

    # 规则1：商用/特殊车辆（约1.5%）
    if (delta_soc > 70) and (hour in [0, 1, 2, 3]):
        return np.random.choice(["300kWh-2C", "500kWh-2C"], p=[0.7, 0.3])

    # 规则2：超快充车型（6C/8C）（约3%）
    elif (delta_soc > 60) and (hour in [10, 11, 12, 13, 17, 18, 19]):
        return np.random.choice(
            ["60kWh-6C", "100kWh-6C", "100kWh-8C"],  # 包含60kWh-6C
            p=[0.3, 0.5, 0.2]  # 分配权重
        )

    # 规则3：中快充车型（4C）（约25%）
    elif delta_soc > 40:
        return np.random.choice(
            ["60kWh-4C", "100kWh-4C", "120kWh-2C"],
            p=[0.5, 0.4, 0.1]
        )

    # 规则4：常规充电（2C车型）（约70.5%）
    else:
        if start_soc < 30:  # 低电量倾向大电池
            return np.random.choice(["100kWh-2C", "120kWh-2C"], p=[0.8, 0.2])
        else:
            return np.random.choice(["60kWh-2C", "100kWh-2C"], p=[0.7, 0.3])


# 4. 应用分配规则
df['vehicle_type'] = df.apply(assign_vehicle_type, axis=1)

# 5. 验证分配比例
dist = df['vehicle_type'].value_counts(normalize=True).sort_index() * 100
print("车辆类型分布比例(%):")
print(dist.round(2))

# 6. 保存结果
output_path = 'ev_data_m_with_vehicle_type1.xlsx'
df.to_excel(output_path, index=False)
print(f"\n结果已保存至: {output_path}")