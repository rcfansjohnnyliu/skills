[← 软件开发](../../../docs/dev.md)　/　读代码与改接口　·　[全部分类](../../../README.md)

# 记录为什么选择这一种技术方案

保存选项、决定和后续影响，便于以后追溯。

**第三方指南** · `guide-agent-skills-documentation-and-adrs`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--documentation-and-adrs) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 技术选择与取舍 | 决策文档 |

本包是中文操作指南。实际执行需要 `agent-skills:documentation-and-adrs` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![当前条件 单机离线，待重审条件 多端并发写入。记录选用 SQLite 的适用边界。](../../../docs/examples/agent-skills--documentation-and-adrs.svg)

在决策记录中保存备选、关键假设和重新评估的触发条件，让维护者知道当时为什么这样选。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--documentation-and-adrs)选择「下载指南」，解压并保留整个 `guide-agent-skills-documentation-and-adrs` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-documentation-and-adrs`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 将这次选择本地 SQLite 的原因整理成 ADR，写清并发假设和重新评估条件。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[改一个文件，会影响哪些模块？](../../../guides/dev/guide-graphify/README.md) · [第一次看一个项目，应该先读哪些文件？](../../../guides/dev/guide-agent-skills-context-engineering/README.md)
