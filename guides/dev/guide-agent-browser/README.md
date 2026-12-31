[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 让浏览器重复一串点击操作

按步骤操作页面，保留截图和交互记录。

**第三方指南** · `guide-agent-browser`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-browser) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 页面地址与复现步骤 | 截图和交互记录 |

本包是中文操作指南。实际执行需要 `agent-browser` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![起始状态 筛选到 PCB，操作后 打开详情再返回。检查筛选条件是否保留。](../../../docs/examples/agent-browser.svg)

同时记录地址、选中分类和首条可见结果。用浏览器后退按钮再跑一遍，比较两种返回方式。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-browser)选择「下载指南」，解压并保留整个 `guide-agent-browser` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-browser`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 在本地测试页按类别筛选、打开详情再返回，记录筛选值是否保留，保存每步截图。不要提交表单。

## 工具与来源

请下载原作者仓库，解压后查找 agent-browser，按原作者说明安装。 需要 agent-browser CLI 和可用浏览器。登录态与真实写入操作应单独处理。

[vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) · [原项目 ZIP](https://github.com/vercel-labs/agent-browser/archive/refs/heads/main.zip)

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [按钮点了没反应，问题出在哪？](../../../guides/dev/guide-agent-skills-browser-testing-with-devtools/README.md)
