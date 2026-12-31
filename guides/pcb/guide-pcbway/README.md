[← PCB 与电子](../../../docs/pcb.md)　/　准备打板和贴片　·　[全部分类](../../../README.md)

# 给 PCBWay 准备制造和代采资料

检查发给工厂的文件是否齐全，列出需要确认的工艺选项。

**第三方指南** · `guide-pcbway`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#pcbway) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 制造文件与供料范围 | 交付清单和待确认项 |

本包是中文操作指南。实际执行需要 `pcbway` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![Gerber 文件 Rev C，钻孔文件 Rev B。文件版本需要重新配套。](../../../docs/examples/pcbway.svg)

把板框、钻孔、物料表和坐标表按版本配对。再列出自供器件的数量和包装要求，避免遗漏。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#pcbway)选择「下载指南」，解压并保留整个 `guide-pcbway` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-pcbway`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 检查 Gerber、钻孔文件、BOM 和贴装坐标是否同版。列出自供连接器的数量、包装说明和需要工厂确认的问题，只准备文件清单。

## 工具与来源

请下载原作者仓库，解压后查找 pcbway，按原作者说明安装。 请说明板厚、层数和装配要求。报价、上传和下单需另行处理。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/pcbway) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[查物料清单里漏了哪些料号](../../../guides/pcb/guide-bom/README.md) · [送嘉立创贴片前核对元件和坐标](../../../guides/pcb/guide-jlcpcb/README.md)
