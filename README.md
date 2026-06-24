# 燕俊恺-25361167-第三次-人工智能编程作业

仓库链接：[sanchezYan/homework3](https://github.com/sanchezYan/homework3)

## 1. 任务拆解与 AI 协作策略

（一）、拆解：采用 “模块化开发，单文件整合” 的策略。将6项作业任务拆解为6个独立的功能模块（函数），各自开发调试后再整合至最终的 homework.py 中以符合模块化要求。在6个task.py文件中分别完成。
（二）AI协作：分模块与ai协作，保证各任务的准确性与质量。

## 2. 核心Prompt迭代记录
在完成任务2数据可视化过程中：
初代 Prompt：
“请根据任务2的数据绘制水平条形图（强制使用 plt.barh）以展示排名。
出现问题：
图表类型不当导致标签重叠（视觉乱码）、数据标签排版混乱
问题分析：
AI 默认使用了竖直柱状图（plt.bar），由于任务2的类别名称较长且数据项较多，X 轴的文本标签严重拥挤、相互重叠。在竖直柱状图顶部添加数值标签时，由于柱子间距过窄，数据文本与相邻柱子或坐标轴重叠，可读性极差。
优化后Prompt：
请根据任务2的数据，使用 matplotlib 绘制24小时刷卡量分布柱状图，并在图上显示具体数据标签。
严格要求：
1、必须在代码开头添加 plt.rcParams['font.sans-serif'] = ['SimHei'] 和 plt.rcParams['axes.unicode_minus'] = False，彻底解决中文乱码和负号显示问题。
2、将 Y 轴设为类别名称，X 轴设为数值，并调大画布尺寸（如 figsize=(10, 8)），确保所有长文本名称标签清晰可见、绝不重叠。
3、在条形右侧清晰标注具体数值，调整字体大小，避免数据标签与图形边缘重叠。
优化后输出正确图像，成功解决问题。

## 3. Debug 记录
运行任务3绘制水平条形图时，控制台出现 FutureWarning 警告：
FutureWarning: Passing `palette` without assigning `hue` is deprecated...
Assign the `y` variable to `hue` and set `legend=False` for the same effect.
提示 Seaborn 未来版本将废弃无 hue 参数直接使用 palette 的写法。
解决过程：
定位问题：原 sns.barplot 代码中仅传入了 palette="Blues_d"，未指定 hue 参数，触发了新版 API 的兼容性警告。
修改代码：根据提示，由于绘制的是水平条形图（分类变量在 Y 轴），将 y='线路号' 同步赋值给 hue，并添加 legend=False 隐藏自动生成的冗余图例。
修复前：
ax = sns.barplot(x='mean_stops', y='线路号', data=top15_routes, palette="Blues_d", orient='h')
修复后：
ax = sns.barplot(
    x='mean_stops', y='线路号', hue='线路号', # 新增 hue 映射
    legend=False,                             # 隐藏多余图例
    data=top15_routes, palette="Blues_d", orient='h'
)
验证结果：重新运行后警告彻底消失，图表的蓝色渐变效果及排版与修改前完全一致，成功消除了版本兼容隐患。

## 4. 人工代码审查
以下为PHP计算核心代码：

#提取交易时间的分钟数(0-59)，为时间分箱做准备

peak_df["minute"] = peak_df["交易时间"].dt.minute

#--- 5分钟粒度计算 ---

#分钟数整除5，将60分钟划分为12个时间箱(编号0-11)

peak_df["5min_bin"] = peak_df["minute"] // 5

#按时间箱分组统计客流量，并提取其中的最大值

max_5min = peak_df.groupby("5min_bin").size().max()

#--- 15分钟粒度计算 ---

#分钟数整除15，将60分钟划分为4个时间箱(编号0-3)

peak_df["15min_bin"] = peak_df["minute"] // 15

#按时间箱分组统计客流量，并提取其中的最大值

max_15min = peak_df.groupby("15min_bin").size().max()

#--- PHF 核心公式计算 ---

#核心逻辑：PHF = 高峰小时总客流 / (每小时区间数 × 最高峰区间客流)

#5分钟粒度：1小时包含12个区间(60/5)

phf5 = peak_total / (12 * max_5min)

#15分钟粒度：1小时包含4个区间(60/15)

phf15 = peak_total / (4 * max_15min)
