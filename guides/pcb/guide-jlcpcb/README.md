[← PCB 与电子](../../../docs/pcb.md)　/　准备打板和贴片　·　[全部分类](../../../README.md)

# 送嘉立创贴片前核对元件和坐标

对照物料表与贴片位置表，标出位号、封装或方向疑点。

**第三方指南** · `guide-jlcpcb`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#jlcpcb) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| BOM、CPL 和板框 | 贴片前核查表 |

本包是中文操作指南。实际执行需要 `jlcpcb` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![BOM 中的 D4 不装配，坐标表中的 D4 仍有贴片坐标。两张表的装配状态冲突。](../../../docs/examples/jlcpcb.svg)

先核对同一个板号和装配版本。对极性元件再结合封装原点与预览图检查方向。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#jlcpcb)选择「下载指南」，解压并保留整个 `guide-jlcpcb` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-jlcpcb`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 交叉核对 BOM 与 CPL，找出缺位号、DNP 冲突和极性器件，列出需要在预览中手工复查的旋转。不上传文件。

## 工具与来源

请下载原作者仓库，解压后查找 jlcpcb，按原作者说明安装。 提供目标工艺和装配面。实时能力、料库与费用以对应订单为准。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/jlcpcb) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[查物料清单里漏了哪些料号](../../../guides/pcb/guide-bom/README.md) · [给 PCBWay 准备制造和代采资料](../../../guides/pcb/guide-pcbway/README.md)
