import pandas as pd
#任务1：数据预处理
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
print("清洗后数据量：", df.shape[0])