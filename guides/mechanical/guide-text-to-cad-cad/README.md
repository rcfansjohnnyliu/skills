[← 机械与 CAD](../../../docs/mechanical.md)　/　把尺寸做成可编辑的模型　·　[全部分类](../../../README.md)

# 按尺寸画出三维零件和切割轮廓

把外形、孔位和厚度变成三维模型及平面加工轮廓。

**第三方指南** · `guide-text-to-cad-cad`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--cad) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 尺寸和几何约束 | 三维模型与切割轮廓 |

本包是中文操作指南。实际执行需要 `text-to-cad:cad` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![零件定义 60 × 40 × 5 mm，中心开孔 Ø8 mm。实体和切割轮廓分开交付。](../../../docs/examples/text-to-cad--cad.svg)

对照同一份尺寸表检查三维厚度和二维轮廓。切割图里应为闭合外框与内孔，不能把尺寸线算成刀路。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--cad)选择「下载指南」，解压并保留整个 `guide-text-to-cad-cad` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-cad`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按 80 × 50 mm 的面板尺寸建模，做四个安装孔，导出 STEP 和闭合 DXF，核对单位。

## 工具与来源

请下载原作者仓库，解压后查找 cad，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/cad) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了板宽，自动跟着移动安装孔](../../../.agents/skills/parametric-part-design/README.md) · [在 Fusion 里做能继续修改的零件](../../../.agents/skills/fusion-native-build/README.md)
