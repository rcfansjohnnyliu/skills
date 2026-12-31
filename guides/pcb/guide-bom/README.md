[← PCB 与电子](../../../docs/pcb.md)　/　准备打板和贴片　·　[全部分类](../../../README.md)

# 查物料清单里漏了哪些料号

从原理图整理用料，指出缺失型号、数量变化和重复项。

**第三方指南** · `guide-bom`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#bom) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 原理图与采购表 | BOM 与差异清单 |

本包是中文操作指南。实际执行需要 `bom` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![电阻 R1 料号完整，电容 C1 缺制造商料号。采购表需补 C1 的信息。](../../../docs/examples/bom.svg)

合并相同料号前保留原始位号，另列不装配件。仅用阻容值合并，容易把不同封装或耐压的器件混在一起。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#bom)选择「下载指南」，解压并保留整个 `guide-bom` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-bom`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照附件中的 KiCad 工程和采购 CSV，合并相同制造商料号，保留位号和 DNP 标记，列出缺料号与封装冲突。

## 工具与来源

请下载原作者仓库，解压后查找 bom，按原作者说明安装。 先确认装配版本和生产套数。采购报价和替代型号需要单独核实。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/bom) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[送嘉立创贴片前核对元件和坐标](../../../guides/pcb/guide-jlcpcb/README.md) · [给 PCBWay 准备制造和代采资料](../../../guides/pcb/guide-pcbway/README.md)
