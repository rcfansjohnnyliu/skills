[← PCB 与电子](../../../docs/pcb.md)　/　画板与检查电路　·　[全部分类](../../../README.md)

# 给嘉立创 EDA 写一个扩展

查出需要调用的接口，整理可调试的示例代码和验证步骤。

**第三方指南** · `guide-easyeda-api`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#easyeda-api) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 对象类型与接口目标 | 可调试的扩展代码 |

本包是中文操作指南。实际执行需要 `easyeda-api` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![选中对象 R3 · C8，导出字段 位号 / 封装 / 坐标。用已知位置检验坐标原点。](../../../docs/examples/easyeda-api.svg)

先在测试工程选两个器件，比对编辑器中的坐标和扩展返回值。再清空选择，检查是否返回空列表。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#easyeda-api)选择「下载指南」，解压并保留整个 `guide-easyeda-api` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-easyeda-api`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 依据当前 API 参考，为专业版写一个只读示例，列出选中器件的位号、封装和坐标。说明如何在测试工程验证返回值。

## 工具与来源

请下载原作者仓库，解压后查找 easyeda-api，按原作者说明安装。 连接桥需 Node.js 依赖和可用的 EDA 环境。先核对宿主版本与接口。

[easyeda/easyeda-api-skill](https://github.com/easyeda/easyeda-api-skill) · [原项目 ZIP](https://github.com/easyeda/easyeda-api-skill/archive/refs/heads/main.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[在嘉立创 EDA 里修改原理图和 PCB](../../../guides/pcb/guide-easyeda-agent/README.md) · [打板前检查 KiCad 原理图和 PCB](../../../guides/pcb/guide-kicad/README.md)
