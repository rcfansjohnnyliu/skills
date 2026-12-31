[← PCB 与电子](../../../docs/pcb.md)　/　选元件、查价格　·　[全部分类](../../../README.md)

# 把元件清单配成立创商城的下单编号

逐项核对封装和规格，把同名但不能替换的型号标出来。

**第三方指南** · `guide-lcsc`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#lcsc) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 型号、封装与目标规格 | C 编号与冲突项 |

本包是中文操作指南。实际执行需要 `lcsc` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![BOM 要求 0603 · 10 µF，候选物料 耐压未标明。保留候选，暂不替换。](../../../docs/examples/lcsc.svg)

把容量、封装、容差、耐压和介质逐列对照。只有封装和容量相同，还不能确认下单编号。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#lcsc)选择「下载指南」，解压并保留整个 `guide-lcsc` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-lcsc`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 给附件中的 0603 电容匹配立创编号。逐一核对容量、耐压、介质和容差，无法唯一确认的行保留候选。

## 工具与来源

请下载原作者仓库，解压后查找 lcsc，按原作者说明安装。 商城库存和贴片可用性分别核对。实时查询需要网络，部分接口需授权。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/lcsc) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[从几十页手册里快速查引脚和电压](../../../guides/pcb/guide-datasheets/README.md) · [给一批元件询价](../../../guides/pcb/guide-mouser/README.md)
