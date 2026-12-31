[← 软件开发](../../../docs/dev.md)　/　部署、上线和持续维护　·　[全部分类](../../../README.md)

# 服务偶尔出问题，应该记录什么？

列出关键日志、监测指标和告警触发条件。

**第三方指南** · `guide-agent-skills-observability-and-instrumentation`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--observability-and-instrumentation) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 请求链路和失败现象 | 监测点和告警草案 |

本包是中文操作指南。实际执行需要 `agent-skills:observability-and-instrumentation` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![记录事件 文件导出结束，汇总指标 耗时与失败率。无需记录文件内容也能定位阶段。](../../../docs/examples/agent-skills--observability-and-instrumentation.svg)

用匿名请求编号关联各阶段，区分排队、生成和写入耗时。检查失败分支是否也产生记录。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--observability-and-instrumentation)选择「下载指南」，解压并保留整个 `guide-agent-skills-observability-and-instrumentation` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-observability-and-instrumentation`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为文件导出设计耗时和失败率指标，避免记录文件内容与个人信息。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[GitHub 上有一项检查一直失败](../../../guides/dev/guide-gh-fix-ci/README.md) · [弄清 GitHub Actions 配置怎么写](../../../guides/dev/guide-github-actions-docs/README.md)
