[← PCB 与电子](../../../docs/pcb.md)　/　选元件、查价格　·　[全部分类](../../../README.md)

# 找有货且符合规格的元件

在 DigiKey 比较候选料号、单价和数据手册。

**第三方指南** · `guide-digikey`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#digikey) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 制造商料号与需求量 | 候选报价与手册链接 |

本包是中文操作指南。实际执行需要 `digikey` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![10 件档 按件报价，100 件档 整盘起订。先统一最小可买数量。](../../../docs/examples/digikey.svg)

把单价和满足包装限制后的订单总价并排写。条目显示有货，也要核对地区、交期和订货单位。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#digikey)选择「下载指南」，解压并保留整个 `guide-digikey` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-digikey`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 查询附件中三个料号在同一地区的 10 件和 100 件价格。列出库存、最小包装量和官方手册链接，只做比价。

## 工具与来源

请下载原作者仓库，解压后查找 digikey，按原作者说明安装。 脚本调用 API 时需配置 DIGIKEY_CLIENT_ID 和 DIGIKEY_CLIENT_SECRET。注明查询时间和币种。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/digikey) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[从几十页手册里快速查引脚和电压](../../../guides/pcb/guide-datasheets/README.md) · [把元件清单配成立创商城的下单编号](../../../guides/pcb/guide-lcsc/README.md)
