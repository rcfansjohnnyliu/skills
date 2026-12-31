[← 软件开发](../../../docs/dev.md)　/　读代码与改接口　·　[全部分类](../../../README.md)

# 给两个程序设计通信接口

明确参数、响应格式和出错时如何处理。

**第三方指南** · `guide-agent-skills-api-and-interface-design`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--api-and-interface-design) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 调用方和数据模型 | 接口契约 |

本包是中文操作指南。实际执行需要 `agent-skills:api-and-interface-design` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![导入第 18 行 缺少设备编号，错误响应 row 18 · missing id。返回原始行号方便修正。](../../../docs/examples/agent-skills--api-and-interface-design.svg)

规定部分成功时的响应格式和重试行为。修正后重复提交，检查成功记录是否被重复创建。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--api-and-interface-design)选择「下载指南」，解压并保留整个 `guide-agent-skills-api-and-interface-design` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-api-and-interface-design`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为批量导入接口设计逐行错误返回，给出重复请求和部分成功的样例。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[改一个文件，会影响哪些模块？](../../../guides/dev/guide-graphify/README.md) · [第一次看一个项目，应该先读哪些文件？](../../../guides/dev/guide-agent-skills-context-engineering/README.md)
