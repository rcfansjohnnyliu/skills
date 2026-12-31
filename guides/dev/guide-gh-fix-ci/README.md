[← 软件开发](../../../docs/dev.md)　/　部署、上线和持续维护　·　[全部分类](../../../README.md)

# GitHub 上有一项检查一直失败

从失败日志定位第一处报错，建议最小修复和重跑方法。

**第三方指南** · `guide-gh-fix-ci`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#gh-fix-ci) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| PR 链接与运行日志 | 诊断摘要与最小修复方案 |

本包是中文操作指南。实际执行需要 `gh-fix-ci` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![失败任务 构建文档，第一处错误 图片路径不存在。复核文件名大小写和提交清单。](../../../docs/examples/gh-fix-ci.svg)

从失败步骤向前找首条有效异常，在本地按相同参数运行。把未上传文件与生成路径错误区分开。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#gh-fix-ci)选择「下载指南」，解压并保留整个 `guide-gh-fix-ci` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-gh-fix-ci`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 检查这个 PR 失败的 GitHub Actions 任务，摘出首个关联错误和复现命令，区分依赖下载失败和测试失败。先只提交诊断。

## 工具与来源

请下载原作者仓库，解压后查找 gh-fix-ci，按原作者说明安装。 需要已认证的 gh CLI 和读取权限。外部 CI 可能只能提供详情链接。

[openai/skills](https://github.com/openai/skills/tree/main/skills/.curated/gh-fix-ci) · [原项目 ZIP](https://github.com/openai/skills/archive/refs/heads/main.zip)

---

[← 返回软件开发](../../../docs/dev.md)　·　[弄清 GitHub Actions 配置怎么写](../../../guides/dev/guide-github-actions-docs/README.md) · [每次提交后自动测试和打包](../../../guides/dev/guide-agent-skills-ci-cd-and-automation/README.md)
