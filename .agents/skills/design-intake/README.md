[← 机械与 CAD](../../../docs/mechanical.md)　/　把照片、图纸或扫描件变成尺寸　·　[全部分类](../../../README.md)

# 手上几版图纸，先用哪一版？

按零件和版本整理资料，列出可靠尺寸与开工前要问的问题。

**自建技能** · `design-intake`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#design-intake) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 图纸、照片与实测 | 文件版本索引、冲突记录和开工前的问题清单 |

## 示例结果

![A 版孔距 48 mm，B 版孔距 52 mm。两张图不能混用。](../../../docs/examples/design-intake.svg)

先查签发记录和配套底座的版本。双方都没写明基准时，补测底座定位孔，比猜哪张图更新更可靠。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#design-intake)选择「下载技能」，解压并保留整个 `design-intake` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `design-intake`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 把附件中的支架资料按版本整理。给每个关键孔标出可信来源、基准和冲突，建议先做哪一步，列出最少需要补测的尺寸。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

**随包资料**　[local-cad-runtime](references/local-cad-runtime.md)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[从照片估算两个孔之间的距离](../../../.agents/skills/image-to-cad/README.md) · [把扫描件还原成能修改的零件](../../../.agents/skills/mesh-to-cad/README.md)
