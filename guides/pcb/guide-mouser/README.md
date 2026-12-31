[← PCB 与电子](../../../docs/pcb.md)　/　选元件、查价格　·　[全部分类](../../../README.md)

# 给一批元件询价

按采购数量整理 Mouser 的价格、缺货项和分档报价。

**第三方指南** · `guide-mouser`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#mouser) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 首选料号清单 | 缺货与价格阶梯 |

本包是中文操作指南。实际执行需要 `mouser` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![20 套需求 60 件，示例库存 45 件。按每套 3 件计算，还缺 15 件。](../../../docs/examples/mouser.svg)

询价时把用量乘以套数，再对照起订量和包装倍数。实际库存以查询时间和对应站点为准。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#mouser)选择「下载指南」，解压并保留整个 `guide-mouser` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-mouser`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按 BOM 中的完整料号批量查询 Mouser。按 20 套需求标出库存不足、最小订量和可能的包装差别，保持原表不变。

## 工具与来源

请下载原作者仓库，解压后查找 mouser，按原作者说明安装。 需要已启用的 MOUSER_SEARCH_API_KEY。无匹配不代表停产。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/mouser) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[从几十页手册里快速查引脚和电压](../../../guides/pcb/guide-datasheets/README.md) · [把元件清单配成立创商城的下单编号](../../../guides/pcb/guide-lcsc/README.md)
