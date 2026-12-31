[← 科研与论文](../../../docs/research.md)　/　做实验与数据分析　·　[全部分类](../../../README.md)

# 把论文里的实验步骤落实到代码

给出最小实现改动和验证脚本，说明如何复现一次实验。

**第三方指南** · `guide-ccf-research-engineer`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#ccf-research-engineer) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 论文、代码和运行配置 | 最小改动和验证脚本 |

本包是中文操作指南。实际执行需要 `ccf-research-engineer` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![论文公式 附加损失项，实现位置 loss.py。先验证权重为零的退化情形。](../../../docs/examples/ccf-research-engineer.svg)

把公式中的每个符号对应到张量和维度。附加权重为零时应能复现原基线，再检查非零权重。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#ccf-research-engineer)选择「下载指南」，解压并保留整个 `guide-ccf-research-engineer` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-ccf-research-engineer`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照论文定位损失函数在仓库中的实现。给出新增项的最小补丁并用小批数据检查维度与梯度，不启动长训练。

## 工具与来源

请下载原作者仓库，解压后查找 ccf-research-engineer，按原作者说明安装。 注明环境、依赖、代码版本和可用算力。区分冒烟测试与完整复现。

[mikubaka88/CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills) · [原项目 ZIP](https://github.com/mikubaka88/CCFA-Skills/archive/refs/heads/main.zip)

---

[← 返回科研与论文](../../../docs/research.md)　·　[验证改进究竟来自哪个模块](../../../guides/research/guide-ccf-experiment-designer/README.md) · [两组实验有差别，差别有多大？](../../../guides/research/guide-statistical-analysis/README.md)
