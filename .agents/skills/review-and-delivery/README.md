[← 机械与 CAD](../../../docs/mechanical.md)　/　核对改动，准备交付　·　[全部分类](../../../README.md)

# 交付前清掉旧图纸和过期模型

列出有效文件、待签字项目和还没做的试装检查。

**自建技能** · `review-and-delivery`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#review-and-delivery) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 作业状态与版本记录 | 交付清单、过期待排除文件与验收缺口 |

## 示例结果

![模型版本 Rev C，交付图纸 Rev B。旧图纸移入待核对清单。](../../../docs/examples/review-and-delivery.svg)

先把版本差异列出来，保留原文件。核对签发记录与重新导出的图纸后，再生成只包含本次交付件的清单。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#review-and-delivery)选择「下载技能」，解压并保留整个 `review-and-delivery` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `review-and-delivery`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 检查当前任务的 G1、G2、G3 状态，列出仍有效的模型、图纸和回执。把待审核、未重开与未试装项目分开，不代替我审批。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了两个孔，其他孔有没有移位？](../../../.agents/skills/cad-geometry-validation/README.md) · [导出模型后，整体尺寸有没有变？](../../../.agents/skills/mechanical-verification/README.md)
