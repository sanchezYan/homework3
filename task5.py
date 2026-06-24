import os
import pandas as pd


def export_driver_info(df):

    #任务5：线路驾驶员信息批量导出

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


if __name__ == "__main__":
    # 测试
    df = pd.read_csv("ICData.csv")

    df = df.dropna(subset=["车辆编号", "驾驶员编号"])

    export_driver_info(df)