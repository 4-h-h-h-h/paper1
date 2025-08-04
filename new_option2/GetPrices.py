import pandas as pd
from datetime import datetime, time, timedelta
from typing import List, Tuple, Union


def get_price_periods() -> List[Tuple[time, time, float]]:
    """定义电价时段"""
    return [
        (time(0, 0, 0), time(8, 0, 0), 0.6244),  # 谷时
        (time(8, 0, 0), time(11, 0, 0), 0.9624),  # 峰时
        (time(11, 0, 0), time(13, 0, 0), 0.6244),  # 谷时
        (time(13, 0, 0), time(17, 0, 0), 0.9624),  # 峰时
        (time(17, 0, 0), time(22, 30, 0), 0.9132),  # 平时
        (time(22, 30, 0), time(23, 59, 59), 0.6244)  # 谷时
    ]


def calculate_minute_prices(
        ev_data: pd.DataFrame,
        charging_time: Union[pd.DataFrame, List[int]],
        price_periods: List[Tuple[time, time, float]] = None
) -> List[List[float]]:
    """
    计算每辆车每分钟的电价

    参数:
        ev_data: 必须包含'start_time'列(需确保是datetime类型)
        charging_time: 充电时间数据(DataFrame或列表)
        price_periods: 自定义电价时段(可选)

    返回:
        二维列表，每行代表一辆车的每分钟电价
    """
    # 设置默认电价时段
    if price_periods is None:
        price_periods = get_price_periods()

    # 处理charging_time输入格式
    if isinstance(charging_time, pd.DataFrame):
        charging_time_read = [int(charging_time.iloc[0, i]) for i in range(len(ev_data))]
    else:
        charging_time_read = charging_time

    # 验证数据长度一致
    if len(ev_data) != len(charging_time_read):
        raise ValueError("ev_data和charging_time长度不一致")

    # 确保start_time是datetime类型
    if not pd.api.types.is_datetime64_any_dtype(ev_data['start_time']):
        ev_data['start_time'] = pd.to_datetime(ev_data['start_time'])

    price_array = []

    for q in range(len(ev_data)):
        start_time = ev_data.loc[q, 'start_time']
        duration = charging_time_read[q]

        car_prices = []
        for minute in range(duration):
            try:
                current_time = start_time + timedelta(minutes=minute)
                # 电价计算逻辑
                t = current_time.time()
                price = price_periods[0][2]  # 默认值
                for start, end, p in price_periods:
                    if start <= end:  # 不跨日
                        if start <= t <= end:
                            price = p
                            break
                    else:  # 跨日
                        if t >= start or t <= end:
                            price = p
                            break
                car_prices.append(price)
            except Exception as e:
                raise ValueError(f"计算车辆{q}的第{minute}分钟电价时出错: {str(e)}")

        price_array.append(car_prices)

    return price_array

# 使用示例
if __name__ == '__main__':
    # 1. 加载数据(示例)
    ev_data = pd.DataFrame({
        'start_time': pd.to_datetime([
            '2023-01-01 09:00:00',
            '2023-01-01 12:30:00',
            '2023-01-01 18:00:00'
        ])
    })

    # 2. 充电时间数据(两种输入形式均可)
    charging_time_df = pd.DataFrame([[120, 90, 180]])  # DataFrame形式
    charging_time_list = [120, 90, 180]  # 列表形式

    # 3. 计算电价
    prices = calculate_minute_prices(ev_data, charging_time_list)

    # 4. 输出结果
    for i, car_prices in enumerate(prices):
        print(f"车辆{i}前5分钟电价: {car_prices[:5]}")