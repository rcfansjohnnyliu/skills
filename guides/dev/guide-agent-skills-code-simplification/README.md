[← 软件开发](../../../docs/dev.md)　/　读代码与改接口　·　[全部分类](../../../README.md)

# 把重复代码整理得更容易维护

指出能合并的逻辑和需要保持不变的行为。

**第三方指南** · `guide-agent-skills-code-simplification`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--code-simplification) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 可工作的现有实现 | 等价重构方案 |

本包是中文操作指南。实际执行需要 `agent-skills:code-simplification` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![原逻辑 两处独立校验，整理后 共用一个函数。错误码和报错顺序保持一致。](../../../docs/examples/agent-skills--code-simplification.svg)

先为两个入口保存相同输入下的预期输出。抽取函数后再测空值、越界和多项同时出错的情况。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--code-simplification)选择「下载指南」，解压并保留整个 `guide-agent-skills-code-simplification` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-code-simplification`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 合并两段重复的输入校验逻辑，保留错误码并运行已有测试。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[改一个文件，会影响哪些模块？](../../../guides/dev/guide-graphify/README.md) · [第一次看一个项目，应该先读哪些文件？](../../../guides/dev/guide-agent-skills-context-engineering/README.md)
