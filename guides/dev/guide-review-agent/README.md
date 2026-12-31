[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 只读审查改动，先别修改文件

标出问题所在的文件、位置和潜在影响。

**第三方指南** · `guide-review-agent`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#review-agent) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 代码差异和预期行为 | 问题位置和影响 |

本包是中文操作指南。实际执行需要 `review-agent` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![CSV 表头 编号重复，当前行为 后列覆盖前列。只读报告潜在的数据丢失。](../../../docs/examples/review-agent.svg)

用两列同名但内容不同的样例解释影响。记录触发路径与预期行为，供维护者确认，不直接改动文件。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#review-agent)选择「下载指南」，解压并保留整个 `guide-review-agent` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-review-agent`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 只读审查刚提交的 CSV 导入改动，优先报告会丢行的问题。

## 工具与来源

这是 Codex 自带的功能。在技能列表里查找 review-agent。可用性取决于客户端版本，无需另装 ZIP。

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md)
