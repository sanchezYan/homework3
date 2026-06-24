import numpy as np
import pandas as pd


def task4_phf_analysis(df):
    """
    任务4：高峰小时系数PHF计算
    """

    # 找到刷卡量最大的小时（高峰小时）
    hour_counts = df["hour"].value_counts()
    peak_hour = hour_counts.idxmax()

    peak_df = df[df["hour"] == peak_hour]

    peak_total = len(peak_df)

    # 转换分钟
    peak_df["minute"] = peak_df["交易时间"].dt.minute

    # 5分钟粒度
    peak_df["5min_bin"] = peak_df["minute"] // 5
    max_5min = peak_df.groupby("5min_bin").size().max()

    # 15分钟粒度
    peak_df["15min_bin"] = peak_df["minute"] // 15
    max_15min = peak_df.groupby("15min_bin").size().max()

    # PHF计算
    phf5 = peak_total / (12 * max_5min)
    phf15 = peak_total / (4 * max_15min)

    print(f"高峰小时：{peak_hour}:00 ~ {peak_hour+1}:00，刷卡量：{peak_total}")
    print(f"最大5分钟刷卡量：{max_5min}，PHF5 = {phf5:.4f}")
    print(f"最大15分钟刷卡量：{max_15min}，PHF15 = {phf15:.4f}")

    return peak_hour, phf5, phf15


if __name__ == "__main__":

    df = pd.read_csv("ICData.csv")
    df["交易时间"] = pd.to_datetime(df["交易时间"])
    df["hour"] = df["交易时间"].dt.hour

    task4_phf_analysis(df)