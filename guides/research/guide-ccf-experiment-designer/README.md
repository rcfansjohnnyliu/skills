[← 科研与论文](../../../docs/research.md)　/　做实验与数据分析　·　[全部分类](../../../README.md)

# 验证改进究竟来自哪个模块

设计逐项移除模块的对照组，明确每组该测的指标。

**第三方指南** · `guide-ccf-experiment-designer`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#ccf-experiment-designer) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 方法假设与资源预算 | 消融矩阵与指标表 |

本包是中文操作指南。实际执行需要 `ccf-experiment-designer` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![对照组 关闭延迟补偿，实验组 启用延迟补偿。保持种子和训练预算一致。](../../../docs/examples/ccf-experiment-designer.svg)

预先约定主要指标与不支持假设的结果。若两组还使用不同数据，就先消除这项混杂。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#ccf-experiment-designer)选择「下载指南」，解压并保留整个 `guide-ccf-experiment-designer` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-ccf-experiment-designer`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为延迟补偿模块设计等训练预算对照。给出对照组、消融项、随机种子策略和表格列名，标出没有跑过的结果。

## 工具与来源

请下载原作者仓库，解压后查找 ccf-experiment-designer，按原作者说明安装。 允许先交付空结果表。设计阶段不要填写虚构数值。

[mikubaka88/CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills) · [原项目 ZIP](https://github.com/mikubaka88/CCFA-Skills/archive/refs/heads/main.zip)

---

[← 返回科研与论文](../../../docs/research.md)　·　[把论文里的实验步骤落实到代码](../../../guides/research/guide-ccf-research-engineer/README.md) · [两组实验有差别，差别有多大？](../../../guides/research/guide-statistical-analysis/README.md)
