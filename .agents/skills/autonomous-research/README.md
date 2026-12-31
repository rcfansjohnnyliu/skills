[← 机械与 CAD](../../../docs/mechanical.md)　/　把照片、图纸或扫描件变成尺寸　·　[全部分类](../../../README.md)

# 根据电机铭牌找对安装图

核对型号后缀，找到对应的安装孔距、定位尺寸和原厂出处。

**自建技能** · `autonomous-research`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#autonomous-research) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 铭牌与完整型号 | 型号后缀、安装尺寸、页码和原厂资料入口 |

## 示例结果

![铭牌后缀 M42-B，下载页型号 M42-A。后缀不一致，暂缓引用。](../../../docs/examples/autonomous-research.svg)

把安装图页码和后缀放在同一行。只要止口、孔距或输出轴有一项无法对应，就保留待确认标记。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#autonomous-research)选择「下载技能」，解压并保留整个 `autonomous-research` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `autonomous-research`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按上传的铭牌核对型号后缀，查原厂安装图与 CAD 下载入口。给出止口、孔距及对应页码，单列相邻型号不可混用的参数。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[从照片估算两个孔之间的距离](../../../.agents/skills/image-to-cad/README.md) · [把扫描件还原成能修改的零件](../../../.agents/skills/mesh-to-cad/README.md)
