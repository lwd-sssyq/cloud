import matplotlib.pyplot as plt
import numpy as np

# ====================== 关键修复：Windows中文字体设置 ======================
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']  # 微软雅黑，Windows系统自带
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
# ======================================================================

# 你的实测数据
labels = ['Pandas(单机)', 'PySpark(1个executor)', 'PySpark(2个executor)']
read_time = [0.84, 8.97, 30.80]
clean_time = [0.01, 3.13, 3.37]
query_time = [0.02, 1.41, 1.48]
total_time = [0.88, 14.65, 37.22]

# ----------------------
# 图表1：各阶段耗时堆叠图
# ----------------------
fig, ax = plt.subplots(figsize=(10, 6))
width = 0.6

# 绘制堆叠柱状图
p1 = ax.bar(labels, read_time, width, label='数据读取', color='#1f77b4')
p2 = ax.bar(labels, clean_time, width, bottom=read_time, label='数据清洗', color='#ff7f0e')
p3 = ax.bar(labels, query_time, width, bottom=np.array(read_time)+np.array(clean_time), label='查询执行', color='#2ca02c')

# 添加数值标签
for i in range(len(labels)):
    ax.text(i, read_time[i]/2, f'{read_time[i]}s', ha='center', va='center', color='white', fontweight='bold')
    ax.text(i, read_time[i]+clean_time[i]/2, f'{clean_time[i]}s', ha='center', va='center', color='white', fontweight='bold')
    ax.text(i, read_time[i]+clean_time[i]+query_time[i]/2, f'{query_time[i]}s', ha='center', va='center', color='white', fontweight='bold')
    ax.text(i, total_time[i]+0.5, f'总计: {total_time[i]}s', ha='center', va='bottom', fontweight='bold', fontsize=12)

ax.set_ylabel('耗时(秒)', fontsize=12)
ax.set_title('不同实现方式各阶段耗时对比', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper left', fontsize=11)
ax.grid(axis='y', linestyle='--', alpha=0.7)

# 保存图片
plt.tight_layout()
plt.savefig('stage_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# ----------------------
# 图表2：总耗时对比图（对数坐标，解决数值差距过大问题）
# ----------------------
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(labels, total_time, width=0.6, color=['#1f77b4', '#ff7f0e', '#2ca02c'])

# 添加数值标签
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
            f'{height}s', ha='center', va='bottom', fontweight='bold', fontsize=12)

ax.set_ylabel('总耗时(秒)', fontsize=12)
ax.set_title('不同实现方式总耗时对比（对数坐标）', fontsize=14, fontweight='bold', pad=20)
ax.set_yscale('log')  # 使用对数坐标，清晰展示巨大的性能差异
ax.grid(axis='y', linestyle='--', alpha=0.7)

# 添加性能倍数标注
ax.text(0.5, 14.65/2, f'比Pandas慢{14.65/0.88:.1f}倍', ha='center', va='center', color='white', fontweight='bold')
ax.text(2, 37.22/2, f'比Pandas慢{37.22/0.88:.1f}倍', ha='center', va='center', color='white', fontweight='bold')

# 保存图片
plt.tight_layout()
plt.savefig('total_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# ----------------------
# 图表3：Amdahl加速比分析图
# ----------------------
# 排除数据读取时间，仅分析分布式执行部分
parallel_1 = 3.13 + 1.41  # 4.54秒
parallel_2 = 3.37 + 1.48  # 4.85秒
theoretical_speedup = [1, 2]
actual_speedup = [1, parallel_1/parallel_2]

fig, ax = plt.subplots(figsize=(10, 6))
x = [1, 2]

ax.plot(x, theoretical_speedup, 'o--', label='理论线性加速比', color='#d62728', linewidth=2)
ax.plot(x, actual_speedup, 'o-', label='实测加速比', color='#1f77b4', linewidth=2)

# 添加数值标签
ax.text(1, 1.05, '1.00x', ha='center', va='bottom', fontweight='bold')
ax.text(2, 2.05, '2.00x', ha='center', va='bottom', fontweight='bold', color='#d62728')
ax.text(2, actual_speedup[1]-0.1, f'{actual_speedup[1]:.2f}x', ha='center', va='top', fontweight='bold', color='#1f77b4')

ax.set_xlabel('Executor数量', fontsize=12)
ax.set_ylabel('加速比', fontsize=12)
ax.set_title('Amdahl定律理论加速比 vs 实测加速比', fontsize=14, fontweight='bold', pad=20)
ax.set_xticks([1, 2])
ax.set_ylim(0, 2.2)
ax.legend(fontsize=11)
ax.grid(linestyle='--', alpha=0.7)

# 添加说明文本
ax.text(1.5, 0.5, '实测加速比<1\n说明分布式开销>并行收益', ha='center', va='center',
        bbox=dict(facecolor='white', alpha=0.8, edgecolor='#d62728', pad=10), fontsize=12)

# 保存图片
plt.tight_layout()
plt.savefig('amdahl_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

print("✅ 图表生成成功！所有中文已正常显示")
print("生成的文件：")
print("- stage_comparison.png（各阶段耗时堆叠图）")
print("- total_comparison.png（总耗时对比图）")
print("- amdahl_comparison.png（Amdahl加速比分析图）")