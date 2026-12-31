[← 机械与 CAD](../../../docs/mechanical.md)　/　把尺寸做成可编辑的模型　·　[全部分类](../../../README.md)

# 交付换电脑也能打开的装配体

生成 SOLIDWORKS 零件和装配文件，找出丢失的引用或错位的零件。

**自建技能** · `solidworks-native-build`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#solidworks-native-build) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 作业、模板与目标版本 | 零件与装配的引用关系、重开结果和未测项 |

## 示例结果

![预期引用 底座和两块垫块，重开装配 垫块 B 缺失。先修复丢失的零件引用。](../../../docs/examples/solidworks-native-build.svg)

把交付副本移到独立目录，断开对原工作目录的依赖后重开。记录每个实例引用的文件，避免本机缓存掩盖缺件。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#solidworks-native-build)选择「下载技能」，解压并保留整个 `solidworks-native-build` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `solidworks-native-build`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按已签发的 SOLIDWORKS 作业生成底座和两个垫块。在交付副本中重开装配，列出零件路径、实例数量、定位偏差和缺失引用。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了板宽，自动跟着移动安装孔](../../../.agents/skills/parametric-part-design/README.md) · [在 Fusion 里做能继续修改的零件](../../../.agents/skills/fusion-native-build/README.md)
