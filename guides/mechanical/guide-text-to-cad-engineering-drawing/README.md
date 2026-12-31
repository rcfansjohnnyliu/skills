[← 机械与 CAD](../../../docs/mechanical.md)　/　核对改动，准备交付　·　[全部分类](../../../README.md)

# 把三维零件转成 PDF 工程图

选择看得清结构的视图，标注关键尺寸，供加工前核对。

**第三方指南** · `guide-text-to-cad-engineering-drawing`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--engineering-drawing) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 零件模型 | PDF 工程图 |

本包是中文操作指南。实际执行需要 `text-to-cad:engineering-drawing` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![主视图 定位孔中心，剖视图 台阶深度。把尺寸放在能看清特征的视图上。](../../../docs/examples/text-to-cad--engineering-drawing.svg)

检查同一个尺寸是否重复标注。再按打印比例检查文字和图框，材料或公差无依据时留待确认。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--engineering-drawing)选择「下载指南」，解压并保留整个 `guide-text-to-cad-engineering-drawing` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-engineering-drawing`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 用这份零件生成三视图，标注孔径、孔距和基准。图框中未知材料留空。

## 工具与来源

请下载原作者仓库，解压后查找 engineering-drawing，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/engineering-drawing) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了两个孔，其他孔有没有移位？](../../../.agents/skills/cad-geometry-validation/README.md) · [导出模型后，整体尺寸有没有变？](../../../.agents/skills/mechanical-verification/README.md)
