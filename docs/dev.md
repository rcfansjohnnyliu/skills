[← 所有分类](../README.md) · [个人作品](portfolio.md) · [安装说明](start.md)

# 软件开发

沿着需求、设计、实现、评审和发布查找工具。每个入口都给出了如何复查结果的具体例子。

**30 项**　 [按关键词查找](https://rcfansjohnnyliu.github.io/catalog.html#dev)　·　[把导入耗时拆开看](../guides/dev/guide-agent-skills-performance-optimization/README.md)

[![把导入耗时拆开看](../docs/examples/agent-skills--performance-optimization.svg)](../guides/dev/guide-agent-skills-performance-optimization/README.md)

## 把需求整理成开发计划

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [说不清需求，先让助手问几个关键问题](../guides/dev/guide-agent-skills-interview-me/README.md) | 已确认需求清单 | 第三方指南 |
| [想做一个产品，第一版该做哪些功能？](../guides/dev/guide-agent-skills-idea-refine/README.md) | 方案取舍与原型范围 | 第三方指南 |
| [动手前先列出不能碰的限制](../guides/dev/guide-agent-skills-constraint-driven-development/README.md) | 约束检查表 | 第三方指南 |
| [把口头需求写成可验收的规格](../guides/dev/guide-agent-skills-spec-driven-development/README.md) | 可验收规格 | 第三方指南 |
| [把一项大改动拆成小任务](../guides/dev/guide-agent-skills-planning-and-task-breakdown/README.md) | 有序工作清单 | 第三方指南 |
| [先交付最小可运行版本](../guides/dev/guide-agent-skills-incremental-implementation/README.md) | 可运行的阶段成果 | 第三方指南 |
| [拿不准技术选型，先找反例](../guides/dev/guide-agent-skills-doubt-driven-development/README.md) | 争议点与验证方案 | 第三方指南 |
| [同时涉及结构、电路和软件，谁先做？](../guides/dev/guide-codex-engineering-engineering-router/README.md) | 专业分工与检查顺序 | 第三方指南 |
| [赛规更新后，哪些项目需要重新验收？](../.agents/skills/competition-rules-review/README.md) | 条款变化、影响范围与需要重新执行的验收项 | 个人扩展 |

## 读代码与改接口

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [改一个文件，会影响哪些模块？](../guides/dev/guide-graphify/README.md) | 依赖路径和关键文件 | 第三方指南 |
| [第一次看一个项目，应该先读哪些文件？](../guides/dev/guide-agent-skills-context-engineering/README.md) | 项目阅读顺序 | 第三方指南 |
| [给两个程序设计通信接口](../guides/dev/guide-agent-skills-api-and-interface-design/README.md) | 接口契约 | 第三方指南 |
| [替换旧接口时怎样避免影响现有用户？](../guides/dev/guide-agent-skills-deprecation-and-migration/README.md) | 迁移步骤与测试 | 第三方指南 |
| [记录为什么选择这一种技术方案](../guides/dev/guide-agent-skills-documentation-and-adrs/README.md) | 决策文档 | 第三方指南 |
| [按官方文档实现一个功能](../guides/dev/guide-agent-skills-source-driven-development/README.md) | 带来源的实现建议 | 第三方指南 |
| [把重复代码整理得更容易维护](../guides/dev/guide-agent-skills-code-simplification/README.md) | 等价重构方案 | 第三方指南 |

## 复现错误、测试与代码审查

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [程序突然报错，先从哪查？](../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) | 最小复现和修复路径 | 第三方指南 |
| [让浏览器重复一串点击操作](../guides/dev/guide-agent-browser/README.md) | 截图和交互记录 | 第三方指南 |
| [按钮点了没反应，问题出在哪？](../guides/dev/guide-agent-skills-browser-testing-with-devtools/README.md) | 复现步骤和截图 | 第三方指南 |
| [合并代码前检查潜在问题](../guides/dev/guide-agent-skills-code-review-and-quality/README.md) | 分级问题列表 | 第三方指南 |
| [只读审查改动，先别修改文件](../guides/dev/guide-review-agent/README.md) | 问题位置和影响 | 第三方指南 |
| [先写一个能复现错误的测试](../guides/dev/guide-agent-skills-test-driven-development/README.md) | 回归测试和实现 | 第三方指南 |
| [页面或程序太慢，先优化哪里？](../guides/dev/guide-agent-skills-performance-optimization/README.md) | 优化前后指标 | 第三方指南 |
| [发布前核对权限与配置](../guides/dev/guide-agent-skills-security-and-hardening/README.md) | 加固清单 | 第三方指南 |

## 部署、上线和持续维护

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [GitHub 上有一项检查一直失败](../guides/dev/guide-gh-fix-ci/README.md) | 诊断摘要与最小修复方案 | 第三方指南 |
| [弄清 GitHub Actions 配置怎么写](../guides/dev/guide-github-actions-docs/README.md) | 带依据的 YAML 建议 | 第三方指南 |
| [每次提交后自动测试和打包](../guides/dev/guide-agent-skills-ci-cd-and-automation/README.md) | 流水线草案 | 第三方指南 |
| [整理 Git 分支与发布版本](../guides/dev/guide-agent-skills-git-workflow-and-versioning/README.md) | 提交与发布计划 | 第三方指南 |
| [正式上线前还有什么没检查？](../guides/dev/guide-agent-skills-shipping-and-launch/README.md) | 发布前检查表 | 第三方指南 |
| [服务偶尔出问题，应该记录什么？](../guides/dev/guide-agent-skills-observability-and-instrumentation/README.md) | 监测点和告警草案 | 第三方指南 |

[← 返回仓库首页](../README.md) · [完整清单](../DIRECTORY.md)
