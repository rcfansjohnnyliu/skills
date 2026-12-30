# 机器人论文与开源项目复现评估

## 把声明拆到可复查的证据

从索引回到论文版本、勘误、作者代码与发布记录，按实际访问日期记录提交、模型和数据。建立论文与多个实现的映射，分开作者实现、第三方复现、集成工程及仅有演示的项目。

| 对象 | 核查内容 |
|---|---|
| 问题可比性 | 机器人结构、自由度、任务定义、传感器、可见观测、地形与扰动 |
| 工程可得性 | 代码提交、依赖锁、模型资产、训练权重、数据、脚本、算力及各自许可 |
| 评估条件 | 基线、训练预算、随机种子、失败次数、评测窗口、成功定义、测量方式 |
| 证据种类 | 作者报告、第三方记录、本次实际复现。标明仿真、跨引擎和实体分别有无证据 |

按需要选择最小复现单元。先确认依赖与资产可得，再设计可离线验证的指标。对不具可比性的成功率拆表。来源缺失标为未发现，不能推断项目没有相关能力。

## 验收样例

仓库存在部署目录，README 却只给了仿真曲线。将部署代码可见与实机结果未核实分别记录。交付“主张、直接证据、适用条件、缺失资源、最小验证、迁移代价”表和可追溯链接。

## 参考资料

- [阅读清单](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/reading-list/README.md)
- [开源总表](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/README.md)
- [串联四足项目](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/projects-and-competition/nhu-himloco-quadruped.md)
- [轮足项目](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/projects-and-competition/rc-wheelleg.md)

本专题独立整理，选题参考 LocoWiki 及其收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial)。请按原文版本和具体项目核验参数与适用条件。
