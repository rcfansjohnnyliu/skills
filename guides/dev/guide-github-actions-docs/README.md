[← 软件开发](../../../docs/dev.md)　/　部署、上线和持续维护　·　[全部分类](../../../README.md)

# 弄清 GitHub Actions 配置怎么写

核对工作流语法和权限，给出带文档依据的配置建议。

**第三方指南** · `guide-github-actions-docs`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#github-actions-docs) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 工作流片段与目标 | 带依据的 YAML 建议 |

本包是中文操作指南。实际执行需要 `github-actions-docs` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![触发事件 提交变更，路径条件 仅文档目录。先判断这次变更是否命中过滤规则。](../../../docs/examples/github-actions-docs.svg)

对照仓库里的工作流文件、实际事件和变更路径，给出本次运行或跳过的依据。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#github-actions-docs)选择「下载指南」，解压并保留整个 `guide-github-actions-docs` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-github-actions-docs`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照 GitHub 官方文档解释这份工作流为何重复运行。给出只修改触发条件的最小 YAML 片段和验证步骤。

## 工具与来源

尚未核实公开下载地址。可以在技能管理器中搜索 github-actions-docs，核对作者后安装。提供当前工作流与目标分支。涉及版本变化时查阅对应版本资料。

---

[← 返回软件开发](../../../docs/dev.md)　·　[GitHub 上有一项检查一直失败](../../../guides/dev/guide-gh-fix-ci/README.md) · [每次提交后自动测试和打包](../../../guides/dev/guide-agent-skills-ci-cd-and-automation/README.md)
