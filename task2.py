import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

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

#测试
if __name__ == "__main__":

    # 读取数据用于单文件测试
    df = pd.read_csv("ICData.csv")

    # 使task2可独立运行（即使没跑task1）
    df["交易时间"] = pd.to_datetime(df["交易时间"])
    df["hour"] = df["交易时间"].dt.hour

    # 调用任务函数
    task2_time_distribution(df)

    print("task2运行完成")