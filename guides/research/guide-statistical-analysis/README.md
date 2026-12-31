[← 科研与论文](../../../docs/research.md)　/　做实验与数据分析　·　[全部分类](../../../README.md)

# 两组实验有差别，差别有多大？

根据数据选择检验方法，报告差异大小和不确定范围。

**第三方指南** · `guide-statistical-analysis`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#statistical-analysis) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 数据表与试验设计 | 效应量、区间与诊断 |

本包是中文操作指南。实际执行需要 `statistical-analysis` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![测量记录 30 次，独立设备 6 台。按设备配对分析。](../../../docs/examples/statistical-analysis.svg)

每台设备的五次技术重复先汇总到设备层，再比较两种控制器的配对误差，报告差值与不确定性。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#statistical-analysis)选择「下载指南」，解压并保留整个 `guide-statistical-analysis` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-statistical-analysis`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按设备编号配对比较两种控制器的误差，区分技术重复和独立样本，解释检验选择，给出效应量和置信区间。

## 工具与来源

请下载原作者仓库，解压后查找 statistical-analysis，按原作者说明安装。 说明实验单元、缺失值与测量次数。计算需可用统计环境。

[K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/statistical-analysis) · [原项目 ZIP](https://github.com/K-Dense-AI/scientific-agent-skills/archive/refs/heads/main.zip)

---

[← 返回科研与论文](../../../docs/research.md)　·　[验证改进究竟来自哪个模块](../../../guides/research/guide-ccf-experiment-designer/README.md) · [把论文里的实验步骤落实到代码](../../../guides/research/guide-ccf-research-engineer/README.md)
