[← 机械与 CAD](../../../docs/mechanical.md)　/　核对改动，准备交付　·　[全部分类](../../../README.md)

# 改了两个孔，其他孔有没有移位？

按同一基准逐孔比对，列出超差和未测的尺寸。

**自建技能** · `cad-geometry-validation`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#cad-geometry-validation) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 基准、孔表与公差 | 按特征编号列出的基准、偏差与公差判定 |

## 示例结果

![孔位允许偏差 0.05 mm，H3 的中心偏移 0.12 mm。未计划修改的 H3 也移动了。](../../../docs/examples/cad-geometry-validation.svg)

先对齐 A、B 基准，再按孔编号逐个配对。找不到对应孔时保留缺测，避免把相邻孔误当成同一个特征。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#cad-geometry-validation)选择「下载技能」，解压并保留整个 `cad-geometry-validation` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `cad-geometry-validation`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按图纸 A、B 基准核对修订前后四个孔的坐标与孔径。将原生重开、STEP 重导入分栏，列出超差值和未测特征。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[导出模型后，整体尺寸有没有变？](../../../.agents/skills/mechanical-verification/README.md) · [交付前清掉旧图纸和过期模型](../../../.agents/skills/review-and-delivery/README.md)
