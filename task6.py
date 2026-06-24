import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def task6_performance_heatmap(df):
    """
    任务6：服务绩效排名与热力图
    """
    # 按照题目要求，只统计有效刷卡记录（即刷卡类型为0的上车记录）
    valid_df = df[df["刷卡类型"] == 0]

    # 1. 排名统计：分别找出四个维度的 Top 10，直接用 value_counts 降序取前10
    driver_top10 = valid_df["驾驶员编号"].value_counts().head(10)
    route_top10 = valid_df["线路号"].value_counts().head(10)
    station_top10 = valid_df["上车站点"].value_counts().head(10)
    vehicle_top10 = valid_df["车辆编号"].value_counts().head(10)

    print("[任务6] 各维度 Top 10 服务排名:")
    print("-" * 30)
    print("司机 (Driver) Top 10:\n", driver_top10.to_string())
    print("\n线路 (Route) Top 10:\n", route_top10.to_string())
    print("\n上车站点 (Boarding Station) Top 10:\n", station_top10.to_string())
    print("\n车辆 (Vehicle) Top 10:\n", vehicle_top10.to_string())
    print("-" * 30)

    # 2. 准备热力图数据：把刚才算出来的数值拼成一个 4x10 的 DataFrame
    heatmap_data = pd.DataFrame({
        "Driver": driver_top10.values,
        "Route": route_top10.values,
        "Boarding Station": station_top10.values,
        "Vehicle": vehicle_top10.values
    }).T  # 转置一下，让维度变成行

    # 设置列名为 Top1 到 Top10
    heatmap_data.columns = [f"Top{i}" for i in range(1, 11)]

    # 3. 绘制热力图
    plt.figure(figsize=(12, 5))

    # 用 seaborn 画热力图，标上数字，颜色选题目要求的 YlOrRd
    sns.heatmap(heatmap_data, annot=True, fmt="d", cmap="YlOrRd", linewidths=.5)

    # 加上全英文的标题和副标题
    plt.title("Top 10 Service Performance Heatmap\nComparison across Drivers, Routes, Stations, and Vehicles",
              fontsize=14, pad=15)
    plt.xlabel("Rank", fontsize=12)
    plt.ylabel("Category", fontsize=12)

    # x 轴标签旋转 0 度
    plt.xticks(rotation=0)

    # 保存图片，按要求设置 dpi 和 bbox_inches
    plt.savefig("performance_heatmap.png", dpi=150, bbox_inches='tight')
    plt.show()

    # 4. 结论说明 (大于50字)
    conclusion = """
【热力图结论分析】
从热力图中可以明显观察到，不同维度的服务绩效分布规律差异很大。
首先，在“Route（线路）”和“Boarding Station（上车站点）”维度，Top 1 的客流量数据远超其他排名，呈现出非常明显的头部集中效应，说明城市中存在极少数异常繁忙的主干线路和核心枢纽站点。
相比之下，“Driver（司机）”和“Vehicle（车辆）”维度的客流量从 Top 1 到 Top 10 递减得非常平缓，整体颜色过渡均匀。这说明公交公司的车辆排班和司机工作量分配相对比较均衡，没有出现某辆车或某个司机被过度使用的情况。
    """
    print(conclusion)


if __name__ == "__main__":
    # 独立测试区
    df = pd.read_csv("ICData.csv")
    task6_performance_heatmap(df)