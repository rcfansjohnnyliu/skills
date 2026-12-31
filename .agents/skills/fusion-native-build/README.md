[← 机械与 CAD](../../../docs/mechanical.md)　/　把尺寸做成可编辑的模型　·　[全部分类](../../../README.md)

# 在 Fusion 里做能继续修改的零件

生成 F3D 后重新打开，核对孔径、厚度和装配位置。

**自建技能** · `fusion-native-build`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#fusion-native-build) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 已签发的 Fusion 作业 | 原生建模作业、保存路径和重开后的尺寸记录 |

## 示例结果

![Fusion 参数 厚度 8 mm，重开后读数 厚度 8 mm。再看孔系是否仍可编辑。](../../../docs/examples/fusion-native-build.svg)

在副本中修改一个命名参数并重新计算，确认孔随之移动。只检查导出的外形，无法判断原生特征是否仍能编辑。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#fusion-native-build)选择「下载技能」，解压并保留整个 `fusion-native-build` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `fusion-native-build`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 在已批准的 Fusion 作业副本上生成法兰。保存后重新打开，核对孔径、厚度、实体数和实例位置，把未测项目单独列出。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了板宽，自动跟着移动安装孔](../../../.agents/skills/parametric-part-design/README.md) · [交付换电脑也能打开的装配体](../../../.agents/skills/solidworks-native-build/README.md)
