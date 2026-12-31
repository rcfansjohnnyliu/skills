[← 软件开发](../../../docs/dev.md)　/　把需求整理成开发计划　·　[全部分类](../../../README.md)

# 拿不准技术选型，先找反例

对关键假设提出质疑，设计成本较低的验证办法。

**第三方指南** · `guide-agent-skills-doubt-driven-development`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--doubt-driven-development) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 拟议方案与假设 | 争议点与验证方案 |

本包是中文操作指南。实际执行需要 `agent-skills:doubt-driven-development` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![当前假设 数据始终很小，反例 一次导入十万行。先验证最容易改变选型的假设。](../../../docs/examples/agent-skills--doubt-driven-development.svg)

用接近预期上限的数据量测一次，提前写明内存和耗时的接受范围，避免凭印象做决定。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--doubt-driven-development)选择「下载指南」，解压并保留整个 `guide-agent-skills-doubt-driven-development` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-doubt-driven-development`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 复核缓存方案，找出使其失效的输入模式，并给出可以验证的反例。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[说不清需求，先让助手问几个关键问题](../../../guides/dev/guide-agent-skills-interview-me/README.md) · [想做一个产品，第一版该做哪些功能？](../../../guides/dev/guide-agent-skills-idea-refine/README.md)
