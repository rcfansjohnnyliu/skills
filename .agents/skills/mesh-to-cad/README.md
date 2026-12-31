[← 机械与 CAD](../../../docs/mechanical.md)　/　把照片、图纸或扫描件变成尺寸　·　[全部分类](../../../README.md)

# 把扫描件还原成能修改的零件

找出能重建的平面和圆柱，标明缺损区域与拟合误差。

**自建技能** · `mesh-to-cad`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#mesh-to-cad) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| STL、OBJ 或 PLY | 拟合几何、误差记录与待补测特征表 |

## 示例结果

![轴颈 A 残差 0.03 mm，轴颈 B 残差 0.21 mm。优先复扫轴颈 B。](../../../docs/examples/mesh-to-cad.svg)

保留两段拟合的覆盖角度。B 段如果只有很短一截圆弧，即使看起来圆滑，也要补扫背面再定直径。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#mesh-to-cad)选择「下载技能」，解压并保留整个 `mesh-to-cad` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `mesh-to-cad`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 分析这份毫米制扫描网格。先恢复主轴，再比较两个轴颈的圆柱拟合，报告覆盖范围和残差，把缺失的倒角保留为待测项。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[从照片估算两个孔之间的距离](../../../.agents/skills/image-to-cad/README.md) · [图纸和实物尺寸不一致，按哪个做？](../../../.agents/skills/measured-reconstruction/README.md)
