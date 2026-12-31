[← 机械与 CAD](../../../docs/mechanical.md)　/　把照片、图纸或扫描件变成尺寸　·　[全部分类](../../../README.md)

# 从照片估算两个孔之间的距离

给一条已知长度的边，就能估出孔距，并知道还要补拍哪个角度。

**自建技能** · `image-to-cad`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#image-to-cad) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 照片与已知尺度 | 照片标尺、估计孔距、误差来源与补拍建议 |

## 示例结果

![面板宽度 120 mm，孔心间距 72 mm。先找同一平面上的标尺。](../../../docs/examples/image-to-cad.svg)

面板在正视图占 800 像素，两孔相距 480 像素，按比例得到 72 mm。若两孔不在标尺平面，补拍正交视图再估算。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#image-to-cad)选择「下载技能」，解压并保留整个 `image-to-cad` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `image-to-cad`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 面板正面宽 120 mm。用两张附件照片估算开孔中心距，标出用作尺度的边和可见轮廓。深度不明的地方给出补拍角度。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[把扫描件还原成能修改的零件](../../../.agents/skills/mesh-to-cad/README.md) · [图纸和实物尺寸不一致，按哪个做？](../../../.agents/skills/measured-reconstruction/README.md)
