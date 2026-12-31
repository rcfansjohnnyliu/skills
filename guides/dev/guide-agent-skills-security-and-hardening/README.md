[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 发布前核对权限与配置

检查访问控制和敏感配置，列出优先加固的地方。

**第三方指南** · `guide-agent-skills-security-and-hardening`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--security-and-hardening) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 工程配置和权限需求 | 加固清单 |

本包是中文操作指南。实际执行需要 `agent-skills:security-and-hardening` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![不应记录 完整会话字段，可保留 请求编号。核对日志脱敏与读取权限。](../../../docs/examples/agent-skills--security-and-hardening.svg)

用虚构数据检查正常和异常两条日志路径，报告只保留字段名与脱敏结果，避免附带任何真实密钥。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--security-and-hardening)选择「下载指南」，解压并保留整个 `guide-agent-skills-security-and-hardening` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-security-and-hardening`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 检查本地项目的日志脱敏与权限配置，提供不暴露密钥的修改建议。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md)
