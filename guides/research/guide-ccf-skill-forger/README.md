[← 科研与论文](../../../docs/research.md)　/　维护论文工具和共享模板　·　[全部分类](../../../README.md)

# 给科研助手补一项新流程

整理现有规则、改动建议和验证改动的测试案例。

**第三方指南** · `guide-ccf-skill-forger`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#ccf-skill-forger) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 技能目录与误触发案例 | 修订建议与回归用例 |

本包是中文操作指南。实际执行需要 `ccf-skill-forger` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![请求 A 帮我改进想法，请求 B 判断是否值得做。分开优化与评审的触发条件。](../../../docs/examples/ccf-skill-forger.svg)

把历史误判变成带预期入口的测试句。新增流程后，再跑原有样例确认没有抢走相邻任务。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#ccf-skill-forger)选择「下载指南」，解压并保留整个 `guide-ccf-skill-forger` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-ccf-skill-forger`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照选题优化与选题评审两个入口，分析这四个误判案例，给出最小描述修改和一组互斥测试。

## 工具与来源

请下载原作者仓库，解压后查找 ccf-skill-forger，按原作者说明安装。 提供真实失败请求。只改影响触发、引用或交付的部分。

[mikubaka88/CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills) · [原项目 ZIP](https://github.com/mikubaka88/CCFA-Skills/archive/refs/heads/main.zip)

---

[← 返回科研与论文](../../../docs/research.md)　·　[统一系列论文的术语和格式](../../../guides/research/guide-nature-shared/README.md) · [查 CCF 系列技能需要准备什么](../../../guides/research/guide-ccf-common/README.md)
