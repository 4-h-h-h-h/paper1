import numpy as np
import matplotlib.pyplot as plt

# 'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
#                   0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
#             'a': [360, 360, 360, 360, 360, 360, 360, 315, 315, 315, 297, 279, 270, 252, 225, 180, 117, 72, 54, 27, 0],
#             'b': [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4.071428571, 4.642857143, 5.214285714, 5.82034632,
#                   6.465507611, 7.132174277, 7.846459992, 8.646459992, 9.646459992,
#                   11.18492153, 13.68492153, 17.01825486, 23.68492153]

# 原始数据
c_data = np.array([0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                   0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0])
a_data = np.array([360, 360, 360, 360, 360, 360, 360, 315, 315, 315, 297, 279, 270, 252, 225, 180, 117, 72, 54, 27, 0])

# 手动确定转折点索引
breaks = [0, 7, 10, 13, 15, 17, 20]

# 设置多项式阶数（后续段落用，比如选3阶）
poly_order = 3

# 保存每一段的拟合（注意第一段特殊处理）
piecewise_poly = []

for i in range(len(breaks) - 1):
    idx_start = breaks[i]
    idx_end = breaks[i + 1] + 1  # 包含最后一个点
    c_seg = c_data[idx_start:idx_end]
    a_seg = a_data[idx_start:idx_end]

    if i == 0:
        # 第一段直接取平均（或者直接定为400）
        coeffs = [0, 0, 0, 360]  # a = 常数
    else:
        # 其余段使用多项式拟合
        coeffs = np.polyfit(c_seg, a_seg, poly_order)

    piecewise_poly.append(coeffs)


# 定义整体piecewise函数
def piecewise_fit_poly(c_input):
    c_input = np.atleast_1d(c_input)
    a_output = np.zeros_like(c_input)

    for i, c_val in enumerate(c_input):
        if c_val <= c_data[breaks[1]]:
            coeffs = piecewise_poly[0]
        elif c_val <= c_data[breaks[2]]:
            coeffs = piecewise_poly[1]
        elif c_val <= c_data[breaks[3]]:
            coeffs = piecewise_poly[2]
        elif c_val <= c_data[breaks[4]]:
            coeffs = piecewise_poly[3]
        elif c_val <= c_data[breaks[5]]:
            coeffs = piecewise_poly[4]
        else:
            coeffs = piecewise_poly[5]

        a_output[i] = np.polyval(coeffs, c_val)

    return a_output if len(a_output) > 1 else a_output[0]


# 测试绘制拟合结果
c_test = np.linspace(0, 1, 200)
a_test = piecewise_fit_poly(c_test)

plt.figure(figsize=(8, 6))
plt.plot(c_data, a_data, 'o', label='Original data')
plt.plot(c_test, a_test, '-', label='Piecewise polynomial fit (modified)')
plt.xlabel('c')
plt.ylabel('a')
plt.title('Piecewise Polynomial Fit (with flat first segment)')
plt.legend()
plt.grid(True)
plt.show()

# 输出每段拟合公式
for i, coeffs in enumerate(piecewise_poly):
    expr = " + ".join([f"{c:.3e}*c^{poly_order - j}" for j, c in enumerate(coeffs)])
    print(f"Segment {i + 1} ({c_data[breaks[i]]} <= c <= {c_data[breaks[i + 1]]}):")
    print(f"a(c) = {expr}\n")
