import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# 任务 3：定义线路站点分析函数

def analyze_route_stops(df, route_col='线路号', stops_col='ride_stops'):

    # 按照 '线路号' 进行分组，分别计算 'ride_stops' 的均值 (mean) 和标准差 (std)
    result = df.groupby(route_col)[stops_col].agg(['mean', 'std']).reset_index()

    # 将计算结果的列名重命名为 'mean_stops' 和 'std_stops'
    result.rename(columns={'mean': 'mean_stops', 'std': 'std_stops'}, inplace=True)

    # 按照平均搭乘站点数 (mean_stops) 进行降序排列
    result = result.sort_values(by='mean_stops', ascending=False).reset_index(drop=True)

    # 填补标准差为 NaN 的情况（当某条线路只有一条乘车记录时，标准差无法计算，用0填补）
    result['std_stops'] = result['std_stops'].fillna(0)

    return result

    # 调用函数与可视化
def plot_route_stops(df):
    # 1. 调用函数并打印结果前 10 行
    route_stats = analyze_route_stops(df)
    print("[任务3] 每条线路的平均搭乘站点数及标准差（前10行）：")
    print(route_stats.head(10))  # 严格按照要求打印前 10 行结果

    # 2. 筛选并重新排序数据
    # 第一步：先取均值最高的前 15 条线路
    top15_routes = route_stats.head(15).copy()

    # 第二步：将这 15 条线路按照“线路号”从小到大（升序）重新排序，以实现图表自上而下按线路号排列
    # 先确保线路号为数值型以便正确进行大小排序（如果是文本类型 '10' 会排在 '2' 前面）
    top15_routes['线路号'] = pd.to_numeric(top15_routes['线路号'])
    top15_routes = top15_routes.sort_values(by='线路号', ascending=True).reset_index(drop=True)

    # 第三步：为了确保 Seaborn 将线路号作为离散分类标签，再转换回字符串类型（并可加上'路'或保持原样）
    top15_routes['线路号'] = top15_routes['线路号'].astype(str)

    # 3. 开始图表绘制工作
    plt.figure(figsize=(10, 8))  # 设置画板大小

    # 使用 seaborn 绘制水平条形图
    # 修复警告：将 y 赋值给 hue，并设置 legend=False
    ax = sns.barplot(
        x='mean_stops',
        y='线路号',
        hue='线路号',  # 显式指定 hue 以消除新版 Seaborn 的 FutureWarning 警告
        legend=False,  # 隐藏多余的图例
        data=top15_routes,
        palette="Blues_d",
        orient='h'
    )

    # 4. 借助 matplotlib 辅助实现 errorbar 误差棒
    # 此时数据对应的索引位置已经跟新排好序的 top15_routes 完全一致
    plt.errorbar(
        x=top15_routes['mean_stops'],  # 误差棒中心的 X 坐标（即均值）
        y=np.arange(len(top15_routes)),  # 误差棒中心的 Y 坐标（第 0 到 14 行，自上而下排列）
        xerr=top15_routes['std_stops'],  # X 方向的误差范围（即标准差）
        fmt='none',  # 不画中心数据点
        c='black',  # 误差棒颜色为黑色
        capsize=5,  # 误差棒两端横线长度
        elinewidth=1  # 误差棒线条宽度
    )

    # 5. 图表细节设置与格式规范
    # 设置全英文的标题和坐标轴标签
    plt.title('Top 15 Routes: Mean Ride Stops (with Std Dev)', fontsize=14)
    plt.xlabel('Mean Ride Stops', fontsize=12)
    plt.ylabel('Route ID', fontsize=12)
    plt.xlim(left=0)  # 强制 x 轴从 0 起始

    # 增加垂直网格线，提升图表的数据可读性
    plt.grid(axis='x', linestyle='--', alpha=0.7)

    # 6. 保存图像，符合工程规范
    plt.savefig('route_stops.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("[任务3] 已保存图像：route_stops.png")
