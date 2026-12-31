[← 软件开发](../../../docs/dev.md)　/　部署、上线和持续维护　·　[全部分类](../../../README.md)

# 正式上线前还有什么没检查？

逐项确认发布条件、回滚准备和上线后的观察点。

**第三方指南** · `guide-agent-skills-shipping-and-launch`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--shipping-and-launch) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 发布候选和运行环境 | 发布前检查表 |

本包是中文操作指南。实际执行需要 `agent-skills:shipping-and-launch` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![上线前 备份与验证，上线后 观察失败率。把回退条件写成明确的检查项。](../../../docs/examples/agent-skills--shipping-and-launch.svg)

为每个观察项写清数据来源、时间窗口与负责人。这里只生成发布计划，实际部署单独执行。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--shipping-and-launch)选择「下载指南」，解压并保留整个 `guide-agent-skills-shipping-and-launch` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-shipping-and-launch`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 列出上线前检查、观察指标和回滚触发条件，只准备计划。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[GitHub 上有一项检查一直失败](../../../guides/dev/guide-gh-fix-ci/README.md) · [弄清 GitHub Actions 配置怎么写](../../../guides/dev/guide-github-actions-docs/README.md)
