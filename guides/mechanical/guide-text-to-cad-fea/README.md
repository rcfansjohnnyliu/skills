[← 机械与 CAD](../../../docs/mechanical.md)　/　核对改动，准备交付　·　[全部分类](../../../README.md)

# 估算零件受力后哪里最容易变形

给定材料、固定位置和载荷，查看应力和位移分布。

**第三方指南** · `guide-text-to-cad-fea`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--fea) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 材料、载荷与约束 | 位移与应力分布 |

本包是中文操作指南。实际执行需要 `text-to-cad:fea` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![粗网格挠度 0.41 mm，细网格挠度 0.43 mm。两次计算相差 0.02 mm。](../../../docs/examples/text-to-cad--fea.svg)

在相同位置比较位移，并查看加载点和固定面。两次结果接近只能说明该量变化较小，仍要核对接触与收敛。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--fea)选择「下载指南」，解压并保留整个 `guide-text-to-cad-fea` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-fea`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按附件载荷分析支架挠度，说明约束、网格和峰值位置，注明粘结接触的适用范围。

## 工具与来源

请下载原作者仓库，解压后查找 fea，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/fea) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了两个孔，其他孔有没有移位？](../../../.agents/skills/cad-geometry-validation/README.md) · [导出模型后，整体尺寸有没有变？](../../../.agents/skills/mechanical-verification/README.md)
