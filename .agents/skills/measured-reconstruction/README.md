[← 机械与 CAD](../../../docs/mechanical.md)　/　把照片、图纸或扫描件变成尺寸　·　[全部分类](../../../README.md)

# 图纸和实物尺寸不一致，按哪个做？

把标注尺寸、实际测量值和允许偏差分开，找出需要补测的位置。

**自建技能** · `measured-reconstruction`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#measured-reconstruction) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 标注图和测量记录 | 按基准整理的尺寸证据表与尺寸链疑点 |

## 示例结果

![图纸标称 20.00 mm，实测读数 20.14 mm。超出上限 0.09 mm。](../../../docs/examples/measured-reconstruction.svg)

若图纸公差为 ±0.05 mm，上限就是 20.05 mm。回到同一定位面复测，再决定是否要调整模型。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#measured-reconstruction)选择「下载技能」，解压并保留整个 `measured-reconstruction` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `measured-reconstruction`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按附件的主视图和 A-A 剖面整理轴承座。以底面和定位孔建基准，把标称、实测、公差和推导尺寸分列，标出无法闭合的尺寸链。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

**随包资料**　[drawing-evidence](references/drawing-evidence.md)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[从照片估算两个孔之间的距离](../../../.agents/skills/image-to-cad/README.md) · [把扫描件还原成能修改的零件](../../../.agents/skills/mesh-to-cad/README.md)
