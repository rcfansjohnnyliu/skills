[← 机械与 CAD](../../../docs/mechanical.md)　/　打印、加工与材料选择　·　[全部分类](../../../README.md)

# 发板件去切割前查工艺问题

按 SendCutSend 要求检查轮廓、孔和折弯位置。

**第三方指南** · `guide-text-to-cad-sendcutsend`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--sendcutsend) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| DXF 或 STEP | 供应商工艺问题表 |

本包是中文操作指南。实际执行需要 `text-to-cad:sendcutsend` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![孔边到折弯线 1.5 mm，示例工艺下限 2.0 mm。需要确认孔位或折弯工艺。](../../../docs/examples/text-to-cad--sendcutsend.svg)

用实际板厚、材质和供应商当前规则重新计算。标清距离量到孔边还是孔心，再提交待确认处。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--sendcutsend)选择「下载指南」，解压并保留整个 `guide-text-to-cad-sendcutsend` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-sendcutsend`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 核对这份折弯件的孔边距、折弯间距和厚度，标出需要供应商确认的项。

## 工具与来源

请下载原作者仓库，解压后查找 sendcutsend，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/sendcutsend) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[估算 3D 打印耗材并准备切片](../../../guides/mechanical/guide-text-to-cad-print3d/README.md) · [判断样品适合哪种加工工艺](../../../guides/mechanical/guide-codex-engineering-manufacturing-engineering/README.md)
