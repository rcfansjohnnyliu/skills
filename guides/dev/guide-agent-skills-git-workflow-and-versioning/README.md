[← 软件开发](../../../docs/dev.md)　/　部署、上线和持续维护　·　[全部分类](../../../README.md)

# 整理 Git 分支与发布版本

安排提交、合并和打标签的顺序，保留回退路径。

**第三方指南** · `guide-agent-skills-git-workflow-and-versioning`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--git-workflow-and-versioning) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 分支与当前改动 | 提交与发布计划 |

本包是中文操作指南。实际执行需要 `agent-skills:git-workflow-and-versioning` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![提交一 锁定现有行为，提交二 调整实现。每一步都保留独立回退点。](../../../docs/examples/agent-skills--git-workflow-and-versioning.svg)

区分行为变化、格式化和测试更新，检查单独撤回某次修改后是否还能运行。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--git-workflow-and-versioning)选择「下载指南」，解压并保留整个 `guide-agent-skills-git-workflow-and-versioning` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-git-workflow-and-versioning`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按功能把当前差异拆成可回退的提交计划，指出依赖顺序，先不改分支。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[GitHub 上有一项检查一直失败](../../../guides/dev/guide-gh-fix-ci/README.md) · [弄清 GitHub Actions 配置怎么写](../../../guides/dev/guide-github-actions-docs/README.md)
