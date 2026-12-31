[← 机械与 CAD](../../../docs/mechanical.md)　/　设计机构、支架与外壳　·　[全部分类](../../../README.md)

# 换了电机，支架该改哪里？

保留原来的安装面和轴线，列出要改的零件以及改完必查的尺寸。

**自建技能** · `mechanical-cad-workflow`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#mechanical-cad-workflow) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 装配基线与改动范围 | 变更范围、保护尺寸和原生文件复核计划 |

## 示例结果

![原电机止口 Ø22 mm，新电机止口 Ø24 mm。支架定位口需要复核。](../../../docs/examples/mechanical-cad-workflow.svg)

锁定安装面和轴心后，再查孔系、止口深度和螺栓空间。定位口直径变化不代表四个安装孔也要移动。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#mechanical-cad-workflow)选择「下载技能」，解压并保留整个 `mechanical-cad-workflow` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `mechanical-cad-workflow`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 根据附件中的装配和新电机图纸制定改型方案。保持安装面和轴线，分别列出改动件、保留项、原生回读和 STEP 复查计划。先不要改文件。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

**随包资料**　[beni-v10](references/beni-v10.md) · [execution-paths](references/execution-paths.md)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[比较丝杆和连杆，选出合适的传动方式](../../../.agents/skills/mechanical-design-automation/README.md) · [设计方便换电池的外壳](../../../.agents/skills/product-enclosure-design/README.md)
