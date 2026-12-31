[← 机械与 CAD](../../../docs/mechanical.md)　/　核对改动，准备交付　·　[全部分类](../../../README.md)

# 导出模型后，整体尺寸有没有变？

核对模型版本、外形、体积和装配位置，分开预测值与实测值。

**自建技能** · `mechanical-verification`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#mechanical-verification) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 冻结定义与文件指纹 | 外廓、体积与实例位姿的版本对照表 |

## 示例结果

![原模型宽度 80.00 mm，重导入宽度 80.00 mm。宽度一致，内孔仍待核对。](../../../docs/examples/mechanical-verification.svg)

外廓相同的零件也可能漏孔。用体积、孔径和实例位姿做第二轮比较，并把读数对应到具体文件版本。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#mechanical-verification)选择「下载技能」，解压并保留整个 `mechanical-verification` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `mechanical-verification`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 核对附件中支架的版本、外形尺寸、体积和装配位姿。将文件指纹与报告对应起来，指出哪些数值来自预测，哪些来自重开测量。

运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[改了两个孔，其他孔有没有移位？](../../../.agents/skills/cad-geometry-validation/README.md) · [交付前清掉旧图纸和过期模型](../../../.agents/skills/review-and-delivery/README.md)
