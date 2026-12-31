[← 机械与 CAD](../../../docs/mechanical.md)　/　把尺寸做成可编辑的模型　·　[全部分类](../../../README.md)

# 改了板宽，自动跟着移动安装孔

用边距控制孔位，改宽后重新算出孔坐标与零件体积。

**自建技能** · `parametric-part-design`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#parametric-part-design) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 轮廓和驱动尺寸 | 可编辑的零件定义、孔位约束和几何预期 |

## 两侧孔心距边各 8 mm

[![把 80 mm 安装板加宽到 100 mm，横向孔距变为 84 mm](../../../docs/media/cad.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-cad)

[打开交互演示](https://rcfansjohnnyliu.github.io/workflows.html#example-cad) · 示例数据。切换两种板宽，观察横向孔距。

把孔位置写成相对板边的约束。板宽从 80 改到 100 mm 后，横向孔距从 64 增至 84 mm，检查纵向孔距和孔径是否保持原值。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#parametric-part-design)选择「下载技能」，解压并保留整个 `parametric-part-design` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `parametric-part-design`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 将 80 × 50 × 10 mm 电机安装板加宽至 100 mm，四个安装孔的孔心仍距相邻板边 8 mm。保留 Ø22 mm 中心孔和四个 Ø6 mm 通孔。给出新的横纵孔距和预期体积。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[在 Fusion 里做能继续修改的零件](../../../.agents/skills/fusion-native-build/README.md) · [交付换电脑也能打开的装配体](../../../.agents/skills/solidworks-native-build/README.md)
