import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
#任务1：数据预处理
print("[任务1]:数据预处理")
# 1. 读取数据 & 基本信息输出
df = pd.read_csv("ICData.csv")

# 打印前5行（用于快速检查数据结构）
print("===== 数据前5行 =====")
print(df.head().to_string())

# 打印基本信息：行数、列数、数据类型
print("\n===== 数据基本信息 =====")
print("行数：", df.shape[0])
print("列数：", df.shape[1])
print("\n各列数据类型：")
print(df.dtypes)

# 2. 时间字段解析 + hour提取
# 将“交易时间”转换为 datetime 类型
df["交易时间"] = pd.to_datetime(df["交易时间"])

# 从 datetime 中提取小时（0~23），构造 hour 字段
df["hour"] = df["交易时间"].dt.hour

print("\n===== 时间字段处理完成（已生成 hour 列）=====")

# 3. 构造 ride_stops（搭乘站点数）
# 计算 |下车站点 - 上车站点|
df["ride_stops"] = (df["下车站点"] - df["上车站点"]).abs()

# 统计 ride_stops == 0 的异常记录数量
zero_count = (df["ride_stops"] == 0).sum()
print("\n===== 异常数据处理 =====")
print("ride_stops=0 异常记录数：", zero_count)

# 删除异常记录
df = df[df["ride_stops"] != 0]

# 4. 缺失值检查、清理
print("\n===== 缺失值统计 =====")
print(df.isnull().sum())

# 如果存在缺失值，直接删除对应行
df = df.dropna()

print("\n===== 数据清洗完成 =====")

#任务2：时间分布分析
def time_distribution(df):
    print("\n[任务2]:时间分布分析")
    # 仅保留上车刷卡记录（刷卡类型=0）
    df = df[df["刷卡类型"] == 0]

    # 转为numpy数组
    hours = df["hour"].values

    # 使用numpy布尔索引统计早晚时段
    early_count = np.sum(hours < 7)
    late_count = np.sum(hours >= 22)

    total = len(hours)

    print("早峰前(<7)刷卡量：", early_count)
    print("深夜(>=22)刷卡量：", late_count)
    print("早峰前占比：{:.2f}%".format(early_count / total * 100))
    print("深夜占比：{:.2f}%".format(late_count / total * 100))

    # 统计24小时分布
    hour_count = np.zeros(24, dtype=int)

    for h in hours:
        hour_count[h] += 1

    # 绘图
    plt.figure(figsize=(10, 5))
    x = np.arange(24)

    # 颜色规则：
    colors = []
    for i in range(24):
        if i < 7:
            colors.append("orange")
        elif i >= 22:
            colors.append("orange")
        else:
            colors.append("steelblue")

    plt.bar(x, hour_count, color=colors, label="Early & Late Highlight")

    plt.xticks(np.arange(0, 24, 2))
    plt.xlabel("Hour")
    plt.ylabel("Swipe Count")
    plt.title("24-Hour Passenger Swipe Distribution")

    plt.grid(axis="y", linestyle="--", alpha=0.5)

    # 单一图例（符合题目要求）
    plt.legend(loc="upper right")

    plt.tight_layout()
    plt.savefig("hour_distribution.png", dpi=150)
    plt.show()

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
    print("\n[任务3]:每条线路的平均搭乘站点数及标准差（前10行）：")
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
    print("[任务3]:已保存图像：route_stops.png")

    #任务4:高峰小时系数PHF计算
def phf_analysis(df):
    print("\n[任务4]:高峰小时系数PHF计算")
    hour_counts = df["hour"].value_counts()
    peak_hour = hour_counts.idxmax()

    peak_df = df[df["hour"] == peak_hour].copy()

    peak_total = len(peak_df)

    peak_df["minute"] = peak_df["交易时间"].dt.minute

    # 这里的原理是用分钟数除以间隔（5或15）取整数商，这样就能把0-59分钟分别归类到对应的第几个时间小格子（箱子）里，实现按时间段打包统计。
    peak_df["5min_bin"] = peak_df["minute"] // 5
    max_5min_bin = peak_df.groupby("5min_bin").size().idxmax()
    max_5min = peak_df.groupby("5min_bin").size().max()

    peak_df["15min_bin"] = peak_df["minute"] // 15
    max_15min_bin = peak_df.groupby("15min_bin").size().idxmax()
    max_15min = peak_df.groupby("15min_bin").size().max()

    start_5min = max_5min_bin * 5
    end_5min = start_5min + 5
    start_15min = max_15min_bin * 15
    end_15min = start_15min + 15

    # PHF的公式逻辑是用整个高峰小时的总客流量，除以“细分区间数乘以该区间内的最大客流量”。对于5分钟粒度一小时有12个区间，所以乘12；15分钟粒度一小时有4个区间，所以乘4。
    phf5 = peak_total / (12 * max_5min)
    phf15 = peak_total / (4 * max_15min)

    print(f"高峰小时：{peak_hour}:00 ~ {peak_hour+1}:00，刷卡量：{peak_total}")
    print(
        f"最大5分钟刷卡量：{max_5min}（{peak_hour}:{start_5min:02d}~{peak_hour}:{end_5min:02d}），PHF5 = {peak_total} / (12 * {max_5min}) = {phf5:.4f}"
    )
    print(
        f"最大15分钟刷卡量：{max_15min}（{peak_hour}:{start_15min:02d}~{peak_hour}:{end_15min:02d}），PHF15 = {peak_total} / (4 * {max_15min}) = {phf15:.4f}"
    )

    return peak_hour, phf5, phf15

    #任务5：线路驾驶员信息批量导出
def export_driver_info(df):

    # 先建立一个专门放txt文件的文件夹
    output_dir = "线路驾驶员信息"
    os.makedirs(output_dir, exist_ok=True)

    # 按照题目要求，过滤出刷卡类型为0、且线路号在1101到1120之间的数据
    df_filtered = df[
        (df["刷卡类型"] == 0) & (df["线路号"] >= 1101) & (df["线路号"] <= 1120)
    ].copy()

    # 顺手转成int整型，不然导出的txt里ID后面全带着个.0，不符合样例格式
    df_filtered["车辆编号"] = df_filtered["车辆编号"].astype(int)
    df_filtered["驾驶员编号"] = df_filtered["驾驶员编号"].astype(int)
    df_filtered["线路号"] = df_filtered["线路号"].astype(int)

    # 获取20条线路的升序列表
    routes = sorted(df_filtered["线路号"].unique())

    print("\n[任务5]:已生成20个文件路径如下：")

    for route in routes:
        route_df = df_filtered[df_filtered["线路号"] == route]

        # 提取车辆编号与驾驶员编号的对应关系，并做去重和排序
        pairs = (
            route_df[["车辆编号", "驾驶员编号"]]
            .drop_duplicates()
            .sort_values(by="车辆编号")
        )

        file_path = os.path.join(output_dir, f"{route}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"线路号: {route}\n")
            for _, row in pairs.iterrows():
                f.write(f"{row['车辆编号']}\t{row['驾驶员编号']}\n")

        # 打印文件生成路径，确认全部输出成功
        print(f"成功生成文件路径: {file_path}")
    # 任务6：服务绩效排名与热力图
def performance_heatmap(df):

    # 统计有效刷卡记录即刷卡类型为0的上车记录
    valid_df = df[df["刷卡类型"] == 0]

    # 1. 排名统计：分别找出四个维度的 Top 10，直接用 value_counts 降序取前10
    driver_top10 = valid_df["驾驶员编号"].value_counts().head(10)
    route_top10 = valid_df["线路号"].value_counts().head(10)
    station_top10 = valid_df["上车站点"].value_counts().head(10)
    vehicle_top10 = valid_df["车辆编号"].value_counts().head(10)

    print("\n[任务6]：各维度 Top 10 服务排名:")
    print("=====Drivers Top 10=====")
    for i, (idx, val) in enumerate(driver_top10.items(), 1):
        print(f"Top {i}: {int(idx)}  count={val}")

    print("\n=====Routes Top 10=====")
    for i, (idx, val) in enumerate(route_top10.items(), 1):
        print(f"Top {i}: {int(idx)}  count={val}")

    print("\n=====Boardings Station Top 10=====")
    for i, (idx, val) in enumerate(station_top10.items(), 1):
        print(f"Top {i}: {int(idx)}  count={val}")

    print("\n=====Vehicles Top 10=====")
    for i, (idx, val) in enumerate(vehicle_top10.items(), 1):
        print(f"Top {i}: {int(idx)}  count={val}")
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

    # 保存图片
    plt.savefig("performance_heatmap.png", dpi=150, bbox_inches='tight')
    plt.show()
    print("\n[任务6]：已保存图像：performance_heatmap.png")
    # 4. 结论说明
    conclusion = """
[任务6]：结论说明
从热力图中可以明显观察到，不同维度的服务绩效分布规律差异很大。
首先，在“Route（线路）”和“Boarding Station（上车站点）”维度，Top 1 的客流量数据远超其他排名，呈现出非常明显的头部集中效应，说明城市中存在极少数异常繁忙的主干线路和核心枢纽站点。
相比节点，“Driver（司机）”和“Vehicle（车辆）”维度的客流量从 Top 1 到 Top 10 递减得非常平缓，整体颜色过渡均匀。这说明公交公司的车辆排班和司机工作量分配相对比较均衡，没有出现某辆车或某个司机被过度使用的情况。
    """
    print(conclusion)

#执行各任务函数模块
time_distribution(df)
plot_route_stops(df)
phf_analysis(df)
export_driver_info(df)
performance_heatmap(df)