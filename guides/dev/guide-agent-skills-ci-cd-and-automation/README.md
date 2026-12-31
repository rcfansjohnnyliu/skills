[← 软件开发](../../../docs/dev.md)　/　部署、上线和持续维护　·　[全部分类](../../../README.md)

# 每次提交后自动测试和打包

规划触发条件、检查步骤和构建产物。

**第三方指南** · `guide-agent-skills-ci-cd-and-automation`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--ci-cd-and-automation) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 构建和测试命令 | 流水线草案 |

本包是中文操作指南。实际执行需要 `agent-skills:ci-cd-and-automation` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![前置任务 单元测试，后续任务 构建文档包。测试未通过时跳过打包。](../../../docs/examples/agent-skills--ci-cd-and-automation.svg)

用成功和故意失败的测试样例各验证一次依赖关系，确认没有把上一次构建的旧产物当作新包。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--ci-cd-and-automation)选择「下载指南」，解压并保留整个 `guide-agent-skills-ci-cd-and-automation` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-ci-cd-and-automation`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 将单元测试与文档构建拆成两项任务，只有测试通过后才能生成候选包。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[GitHub 上有一项检查一直失败](../../../guides/dev/guide-gh-fix-ci/README.md) · [弄清 GitHub Actions 配置怎么写](../../../guides/dev/guide-github-actions-docs/README.md)
