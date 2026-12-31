[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 先写一个能复现错误的测试

用失败用例确认问题，再通过同一测试验证修复。

**第三方指南** · `guide-agent-skills-test-driven-development`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--test-driven-development) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 预期行为与复现输入 | 回归测试和实现 |

本包是中文操作指南。实际执行需要 `agent-skills:test-driven-development` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![输入夹具 末尾一个空行，预期结果 只导入有效记录。先让测试准确复现多出一行的问题。](../../../docs/examples/agent-skills--test-driven-development.svg)

修复后分别跑带空行和不带空行的文件。另测中间字段为空的有效记录，防止过滤范围过宽。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--test-driven-development)选择「下载指南」，解压并保留整个 `guide-agent-skills-test-driven-development` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-test-driven-development`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为 CSV 末行为空的故障先补测试，再做最小修复并复跑。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md)
