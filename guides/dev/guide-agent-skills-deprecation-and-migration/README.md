[← 软件开发](../../../docs/dev.md)　/　读代码与改接口　·　[全部分类](../../../README.md)

# 替换旧接口时怎样避免影响现有用户？

按调用者安排兼容期、迁移顺序和回归测试。

**第三方指南** · `guide-agent-skills-deprecation-and-migration`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--deprecation-and-migration) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 新旧接口与调用点 | 迁移步骤与测试 |

本包是中文操作指南。实际执行需要 `agent-skills:deprecation-and-migration` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![旧字段 deviceId，新字段 device_id。先约定双字段并存时的行为。](../../../docs/examples/agent-skills--deprecation-and-migration.svg)

保留旧客户端的回归样例，明确冲突优先级、弃用通知和回退方式。迁移完成前观察旧入口使用量。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--deprecation-and-migration)选择「下载指南」，解压并保留整个 `guide-agent-skills-deprecation-and-migration` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-deprecation-and-migration`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为旧版导出接口设计兼容期、弃用提示和回退条件，列出仍依赖它的模块。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[改一个文件，会影响哪些模块？](../../../guides/dev/guide-graphify/README.md) · [第一次看一个项目，应该先读哪些文件？](../../../guides/dev/guide-agent-skills-context-engineering/README.md)
