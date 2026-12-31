[← 软件开发](../../../docs/dev.md)　/　把需求整理成开发计划　·　[全部分类](../../../README.md)

# 动手前先列出不能碰的限制

整理兼容性、期限和资源约束，逐条给出检查方法。

**第三方指南** · `guide-agent-skills-constraint-driven-development`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--constraint-driven-development) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 质量目标与资源上限 | 约束检查表 |

本包是中文操作指南。实际执行需要 `agent-skills:constraint-driven-development` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![需求 离线可用，验收动作 断网后重新打开。把约束改写成可以执行的检查。](../../../docs/examples/agent-skills--constraint-driven-development.svg)

定义本机已有数据、网络状态和预期结果，再加上内存上限与目标版本。每项都要能明确判断是否满足。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--constraint-driven-development)选择「下载指南」，解压并保留整个 `guide-agent-skills-constraint-driven-development` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-constraint-driven-development`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 把离线可用、内存限制和兼容性要求写成可测的验收条件。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[说不清需求，先让助手问几个关键问题](../../../guides/dev/guide-agent-skills-interview-me/README.md) · [想做一个产品，第一版该做哪些功能？](../../../guides/dev/guide-agent-skills-idea-refine/README.md)
