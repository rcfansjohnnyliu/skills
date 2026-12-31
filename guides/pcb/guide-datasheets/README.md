[← PCB 与电子](../../../docs/pcb.md)　/　选元件、查价格　·　[全部分类](../../../README.md)

# 从几十页手册里快速查引脚和电压

标出每个参数的页码、测试条件和适用型号。

**第三方指南** · `guide-datasheets`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#datasheets) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 器件型号与规格书 | 带页码的引脚与参数表 |

本包是中文操作指南。实际执行需要 `datasheets` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![手册 A 条件 25 °C 典型值，手册 B 条件 全温区最大值。两个电流数字不能直接排序。](../../../docs/examples/datasheets.svg)

提取同一型号后缀、同一电压下的数据，保留页码与表头。遇到典型值和上限混排，分列展示。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#datasheets)选择「下载指南」，解压并保留整个 `guide-datasheets` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-datasheets`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 从这两份 PDF 提取完整后缀对应的引脚表、推荐电压和静态电流，标注页码、温度和测试条件，指出不可直接比较的项。

## 工具与来源

请下载原作者仓库，解压后查找 datasheets，按原作者说明安装。 指定封装、版本和目标页。扫描模糊的脚号应回看原页。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/datasheets) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[把元件清单配成立创商城的下单编号](../../../guides/pcb/guide-lcsc/README.md) · [给一批元件询价](../../../guides/pcb/guide-mouser/README.md)
