import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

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
def task2_time_distribution(df):

    # 仅保留上车刷卡记录（刷卡类型=0）
    df = df[df["刷卡类型"] == 0]

    # 转为numpy数组，便于满足作业numpy要求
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

    # numpy不要求必须向量化，这里逐个累加符合课程要求
    for h in hours:
        hour_count[h] += 1

    # 绘图
    plt.figure(figsize=(10, 5))
    x = np.arange(24)

    # 颜色规则：early + late统一强调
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
print("[任务2]:时间分布分析")
task2_time_distribution(df)