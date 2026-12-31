[← 机械与 CAD](../../../docs/mechanical.md)　/　设计机构、支架与外壳　·　[全部分类](../../../README.md)

# 提前检查零件装在一起会不会碰撞

排好关节轴线和零件位置，筛出不同姿态下可能干涉的部位。

**自建技能** · `assembly-layout`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#assembly-layout) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 外形、轴线与行程 | 实例位置、姿态和优先复查的干涉零件对 |

## 示例结果

![展开姿态 外廓分离，收起姿态 重叠 2 mm。只复核发生重叠的零件对。](../../../docs/examples/assembly-layout.svg)

包围盒相交只能缩小排查范围。保留实例名、坐标系和关节角度，再用实体几何确认是否真的碰撞。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#assembly-layout)选择「下载技能」，解压并保留整个 `assembly-layout` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `assembly-layout`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 用附件中三个零件的外廓建立布局。以底板中心为原点，给出左右支座的实例位姿，并筛查两个指定姿态下的包围盒重叠。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[比较丝杆和连杆，选出合适的传动方式](../../../.agents/skills/mechanical-design-automation/README.md) · [设计方便换电池的外壳](../../../.agents/skills/product-enclosure-design/README.md)
