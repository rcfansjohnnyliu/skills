[← 机械与 CAD](../../../docs/mechanical.md)　/　设计机构、支架与外壳　·　[全部分类](../../../README.md)

# 比较丝杆和连杆，选出合适的传动方式

根据负载、行程和动作时间比较方案，列出样机要测的关键数据。

**自建技能** · `mechanical-design-automation`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#mechanical-design-automation) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 负载与动作周期 | 传动方案对照、估算前提与样机测量计划 |

## 示例结果

![升降目标 80 mm / 2 s，平均直线速度 40 mm/s。先比较相同的输出要求。](../../../docs/examples/mechanical-design-automation.svg)

若丝杆每转前进 4 mm，匀速段按平均速度折算为 600 rpm。连杆还需知道各姿态的力臂，才能继续比较扭矩。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#mechanical-design-automation)选择「下载技能」，解压并保留整个 `mechanical-design-automation` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `mechanical-design-automation`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 机身质量 8 kg，左右两腿对称支撑，目标是 2 秒内升高 80 mm。比较丝杆与连杆两条路线，列出估算所缺的杆长和效率，给出首件应测的三项数据。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

**随包资料**　[cad-step-verification](references/cad-step-verification.md) · [joint-design](references/joint-design.md) · [library](references/library.md) · [machine-elements](references/machine-elements.md) · [全部资料](references/)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[设计方便换电池的外壳](../../../.agents/skills/product-enclosure-design/README.md) · [提前检查零件装在一起会不会碰撞](../../../.agents/skills/assembly-layout/README.md)
