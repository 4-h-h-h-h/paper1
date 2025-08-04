import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline

# 'c': [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
#                   0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0],
#             'a': [400, 400, 400, 400, 400, 400, 400, 350, 350, 350, 330, 310, 300, 280, 250, 200, 130, 80, 60, 30, 0],
#             'b': [0, 0.75, 1.5, 2.25, 3, 3.75, 4.5, 5.25, 6.107142857, 6.964285714, 7.821428571, 8.730519481,
#                   9.698261416, 10.69826142, 11.76968999, 12.96968999, 14.46968999, 16.7773823, 20.5273823, 25.5273823, 35.5273823]

# 原始数据
c_data = np.array([0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                   0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0])
a_data = np.array([400, 400, 400, 400, 400, 400, 400, 350, 350, 350, 330,
                   310, 300, 280, 250, 200, 130, 80, 60, 30, 0])
b_data = np.array([0, 0.75, 1.5, 2.25, 3, 3.75, 4.5, 5.25, 6.107142857, 6.964285714, 7.821428571, 8.730519481,
                   9.698261416, 10.69826142, 11.76968999, 12.96968999, 14.46968999, 16.7773823, 20.5273823, 25.5273823, 35.5273823])

# 手动确定转折点索引
# breaks = [0, 7, 10, 13, 15, 17, 20]
#
# # 设置多项式阶数（后续段落用，比如选3阶）
# poly_order = 3
#
# # 保存每一段的拟合（注意第一段特殊处理）
# piecewise_poly = []
#
# for i in range(len(breaks) - 1):
#     idx_start = breaks[i]
#     idx_end = breaks[i + 1] + 1  # 包含最后一个点
#     c_seg = c_data[idx_start:idx_end]
#     a_seg = a_data[idx_start:idx_end]

    # if i == 0:
    #     # 第一段直接取平均（或者直接定为400）
    #     coeffs = [0, 0, 0, 400]  # a = 常数
    # else:
    #     # 其余段使用多项式拟合
    #     coeffs = np.polyfit(c_seg, a_seg, poly_order)
    #
    # piecewise_poly.append(coeffs)


# 定义整体piecewise函数
# def piecewise_fit_poly(c_input):
#     c_input = np.atleast_1d(c_input)
#     a_output = np.zeros_like(c_input)
#
#     for i, c_val in enumerate(c_input):
#         if c_val <= c_data[breaks[1]]:
#             coeffs = piecewise_poly[0]
#         elif c_val <= c_data[breaks[2]]:
#             coeffs = piecewise_poly[1]
#         elif c_val <= c_data[breaks[3]]:
#             coeffs = piecewise_poly[2]
#         elif c_val <= c_data[breaks[4]]:
#             coeffs = piecewise_poly[3]
#         elif c_val <= c_data[breaks[5]]:
#             coeffs = piecewise_poly[4]
#         else:
#             coeffs = piecewise_poly[5]
#
#         a_output[i] = np.polyval(coeffs, c_val)
#
#     return a_output if len(a_output) > 1 else a_output[0]
#
#
# # 测试绘制拟合结果
# c_test = np.linspace(0, 1, 200)
# a_test = piecewise_fit_poly(c_test)
#
# plt.figure(figsize=(8, 6))
# plt.plot(c_data, a_data, 'o', label='Original data')
# plt.plot(c_test, a_test, '-', label='Piecewise polynomial fit (modified)')
# plt.xlabel('c')
# plt.ylabel('a')
# plt.title('Piecewise Polynomial Fit (with flat first segment)')
# plt.legend()
# plt.grid(True)
# plt.show()

#功率和时间拟合
# 断点
b_breaks = [0, 4.5, 7.0, 11.77, 16.78, 35.53]

# 定义拟合段
piecewise_funcs = []

# 第一段常数400
piecewise_funcs.append(lambda x: 400*np.ones_like(x))

# 第二段常数350
piecewise_funcs.append(lambda x: 350*np.ones_like(x))

# 后三段用样条拟合
for i in range(2, len(b_breaks) - 1):
    b_start = b_breaks[i]
    b_end = b_breaks[i+1]
    idx = (b_data >= b_start) & (b_data <= b_end)
    b_seg = b_data[idx]
    a_seg = a_data[idx]

    # 样条拟合，边界条件设置为自然边界（second derivative = 0）
    cs = CubicSpline(b_seg, a_seg, bc_type='natural')
    piecewise_funcs.append(cs)

# 定义整体piecewise函数
def piecewise_fit_ab_spline(b_input):
    b_input = np.atleast_1d(b_input)
    a_output = np.zeros_like(b_input, dtype=float)

    for i, b_val in enumerate(b_input):
        if b_val <= b_breaks[1]:
            f = piecewise_funcs[0]
        elif b_val <= b_breaks[2]:
            f = piecewise_funcs[1]
        elif b_val <= b_breaks[3]:
            f = piecewise_funcs[2]
        elif b_val <= b_breaks[4]:
            f = piecewise_funcs[3]
        else:
            f = piecewise_funcs[4]

        a_output[i] = f(b_val)

    return a_output if len(a_output) > 1 else a_output[0]

# 画图对比
b_test = np.linspace(0, 36, 300)
a_test = piecewise_fit_ab_spline(b_test)

plt.figure(figsize=(9, 6))
plt.plot(b_data, a_data, 'o', label='Original Data')
plt.plot(b_test, a_test, '-', label='Piecewise Cubic Spline Fit')
plt.xlabel('b')
plt.ylabel('a')
plt.title('Piecewise Fit with Constant and Cubic Spline Segments')
plt.legend()
plt.grid(True)
plt.show()

# 输出拟合函数表达式
# for i, coeffs in enumerate(piecewise_funcs):
#     expr = " + ".join([f"{c:.3e}*b^{bc_type - j}" for j, c in enumerate(coeffs)])
#     print(f"Segment {i + 1} (b ∈ [{b_breaks[i]}, {b_breaks[i+1]}]):")
#     print(f"  a(b) = {expr}\n")
print("\n拟合函数表达式（分段函数 a(b)）：\n")

for i in range(len(b_breaks) - 1):
    b_start = b_breaks[i]
    b_end = b_breaks[i + 1]
    print(f"Segment {i + 1}: b ∈ [{b_start:.2f}, {b_end:.2f}]")

    if i == 0:
        print("  a(b) = 400")
    elif i == 1:
        print("  a(b) = 350")
    else:
        cs = piecewise_funcs[i]
        knots = cs.x  # 节点
        for j in range(len(knots) - 1):
            k0 = knots[j]
            k1 = knots[j + 1]
            coeffs = cs.c[:, j]  # [b^3, b^2, b^1, b^0]
            expr = (f"  a(b) = {coeffs[0]:+.3e}*(b-{k0:.5f})^3 "
                    f"+ {coeffs[1]:+.3e}*(b-{k0:.5f})^2 "
                    f"+ {coeffs[2]:+.3e}*(b-{k0:.5f}) "
                    f"+ {coeffs[3]:+.3e},  for b ∈ [{k0:.5f}, {k1:.5f}]")
            print(expr)
    print()


# 输出每段拟合公式
# for i, coeffs in enumerate(piecewise_poly):
#     expr = " + ".join([f"{c:.3e}*c^{poly_order - j}" for j, c in enumerate(coeffs)])
#     print(f"Segment {i + 1} ({c_data[breaks[i]]} <= c <= {c_data[breaks[i + 1]]}):")
#     print(f"a(c) = {expr}\n")

