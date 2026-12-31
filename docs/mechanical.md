[← 所有分类](../README.md) · [个人作品](portfolio.md) · [安装说明](start.md)

# 机械与 CAD

从照片或图纸取尺寸，建立能继续编辑的零件，再检查装配干涉、导出偏差和交付文件。

**24 项**　 [按关键词查找](https://rcfansjohnnyliu.github.io/catalog.html#mechanical)　·　[改一块电机安装板](../.agents/skills/parametric-part-design/README.md)

[![改一块电机安装板](../docs/media/cad.png)](../.agents/skills/parametric-part-design/README.md)

## 把照片、图纸或扫描件变成尺寸

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [从照片估算两个孔之间的距离](../.agents/skills/image-to-cad/README.md) | 照片标尺、估计孔距、误差来源与补拍建议 | 自建技能 |
| [把扫描件还原成能修改的零件](../.agents/skills/mesh-to-cad/README.md) | 拟合几何、误差记录与待补测特征表 | 自建技能 |
| [图纸和实物尺寸不一致，按哪个做？](../.agents/skills/measured-reconstruction/README.md) | 按基准整理的尺寸证据表与尺寸链疑点 | 自建技能 |
| [手上几版图纸，先用哪一版？](../.agents/skills/design-intake/README.md) | 文件版本索引、冲突记录和开工前的问题清单 | 自建技能 |
| [根据电机铭牌找对安装图](../.agents/skills/autonomous-research/README.md) | 型号后缀、安装尺寸、页码和原厂资料入口 | 自建技能 |

## 设计机构、支架与外壳

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [比较丝杆和连杆，选出合适的传动方式](../.agents/skills/mechanical-design-automation/README.md) | 传动方案对照、估算前提与样机测量计划 | 自建技能 |
| [设计方便换电池的外壳](../.agents/skills/product-enclosure-design/README.md) | 分壳方案、固定方式、走线与拆装检查表 | 自建技能 |
| [提前检查零件装在一起会不会碰撞](../.agents/skills/assembly-layout/README.md) | 实例位置、姿态和优先复查的干涉零件对 | 自建技能 |
| [换了电机，支架该改哪里？](../.agents/skills/mechanical-cad-workflow/README.md) | 变更范围、保护尺寸和原生文件复核计划 | 自建技能 |
| [检查零件强度和配合间隙](../guides/mechanical/guide-codex-engineering-mechanical-design/README.md) | 强度初算与公差表 | 第三方指南 |

## 把尺寸做成可编辑的模型

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [改了板宽，自动跟着移动安装孔](../.agents/skills/parametric-part-design/README.md) | 可编辑的零件定义、孔位约束和几何预期 | 自建技能 |
| [在 Fusion 里做能继续修改的零件](../.agents/skills/fusion-native-build/README.md) | 原生建模作业、保存路径和重开后的尺寸记录 | 自建技能 |
| [交付换电脑也能打开的装配体](../.agents/skills/solidworks-native-build/README.md) | 零件与装配的引用关系、重开结果和未测项 | 自建技能 |
| [按尺寸画出三维零件和切割轮廓](../guides/mechanical/guide-text-to-cad-cad/README.md) | 三维模型与切割轮廓 | 第三方指南 |
| [给三维模型做产品展示图](../guides/mechanical/guide-text-to-cad-render/README.md) | 产品图或演示视频 | 第三方指南 |

## 核对改动，准备交付

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [改了两个孔，其他孔有没有移位？](../.agents/skills/cad-geometry-validation/README.md) | 按特征编号列出的基准、偏差与公差判定 | 自建技能 |
| [导出模型后，整体尺寸有没有变？](../.agents/skills/mechanical-verification/README.md) | 外廓、体积与实例位姿的版本对照表 | 自建技能 |
| [交付前清掉旧图纸和过期模型](../.agents/skills/review-and-delivery/README.md) | 交付清单、过期待排除文件与验收缺口 | 自建技能 |
| [把三维零件转成 PDF 工程图](../guides/mechanical/guide-text-to-cad-engineering-drawing/README.md) | PDF 工程图 | 第三方指南 |
| [估算零件受力后哪里最容易变形](../guides/mechanical/guide-text-to-cad-fea/README.md) | 位移与应力分布 | 第三方指南 |

## 打印、加工与材料选择

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [估算 3D 打印耗材并准备切片](../guides/mechanical/guide-text-to-cad-print3d/README.md) | G-code 和用料估算 | 第三方指南 |
| [发板件去切割前查工艺问题](../guides/mechanical/guide-text-to-cad-sendcutsend/README.md) | 供应商工艺问题表 | 第三方指南 |
| [判断样品适合哪种加工工艺](../guides/mechanical/guide-codex-engineering-manufacturing-engineering/README.md) | 试制工艺路线 | 第三方指南 |
| [排查材料开裂或加工后失效的原因](../guides/mechanical/guide-codex-engineering-materials-process-rd/README.md) | 失效假设和验证矩阵 | 第三方指南 |

[← 返回仓库首页](../README.md) · [完整清单](../DIRECTORY.md)
