[← 机械与 CAD](../../../docs/mechanical.md)　/　打印、加工与材料选择　·　[全部分类](../../../README.md)

# 估算 3D 打印耗材并准备切片

按打印机配置生成打印路径和用料估算，打印前仍需预览。

**第三方指南** · `guide-text-to-cad-print3d`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--print3d) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 模型和打印机配置 | G-code 和用料估算 |

本包是中文操作指南。实际执行需要 `text-to-cad:print3d` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![层高 0.20 mm，等层高零件 120 层。24 mm 高度可做切片交叉检查。](../../../docs/examples/text-to-cad--print3d.svg)

这个层数假设首层与其余各层等高且不含底筏。再看悬空面、支撑和切片报告里的材料用量。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--print3d)选择「下载指南」，解压并保留整个 `guide-text-to-cad-print3d` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-print3d`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按指定喷嘴、材料和层高切片这份 STL，核对尺寸并预览支撑，只生成文件。

## 工具与来源

请下载原作者仓库，解压后查找 print3d，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/print3d) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回机械与 CAD](../../../docs/mechanical.md)　·　[发板件去切割前查工艺问题](../../../guides/mechanical/guide-text-to-cad-sendcutsend/README.md) · [判断样品适合哪种加工工艺](../../../guides/mechanical/guide-codex-engineering-manufacturing-engineering/README.md)
