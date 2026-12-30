# 自定义强化学习任务检查的离线输入

envs 是字符串环境编号，reset 是本次重置的非空真子集。pre 和 post 是同一步、无物理推进时部分重置函数调用前后的历史向量副本。reset_history 取任务定义的预期初始化向量。widths 提供观测、动作、历史展开宽度。atol 是向量绝对容差。samples 对每个环境分别提供 zero 和 probe（非零）的独立短步样本，含 obs、action、reward、terminated 和 truncated。action_abs_max 为统一动作空间上限，不同关节上限先规范化。

工具核对维度、有限性、动作范围、终止标志和历史隔离。示例只重置 a，b 的历史必须保持。episode_boundary 需要检查原因，不能仅据此认定错误。内部状态与返回观测不同的自动重置实现须在正确的函数边界采样。 NaN、Inf 和 -Inf 可按同名字符串记录，脚本会定位环境、阶段、字段与槽位。

## 工程数据补充说明

reset 给调用方要求重置的环境。unexpected_changes 为未请求重置却发生超差的历史，untouched 只包含历史在容差内的未请求重置环境。后者不证明物理状态、奖励缓存和随机数发生器都未受影响，应独立核对。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [Isaac Lab](https://github.com/isaac-sim/IsaacLab/blob/main/source/isaaclab/isaaclab/envs/manager_based_rl_env.py)
- [Ch22.7 环境排障](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch22_DIY%E5%AE%9E%E6%88%98_%E4%BB%8E%E8%87%AA%E5%AE%9A%E4%B9%89%E6%9C%BA%E5%99%A8%E4%BA%BA%E5%88%B0%E5%AE%8C%E6%95%B4%E8%AE%AD%E7%BB%83.md?plain=1#L1621)
- [mjlab 管理器](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/40_%E4%BB%BF%E7%9C%9F/S03B_mjlab%E6%B7%B1%E5%BA%A6%E5%AE%9E%E6%88%98.md?plain=1#L903)
- [四足训练流程](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch13_%E5%9B%9B%E8%B6%B3Locomotion_%E9%80%9F%E5%BA%A6%E8%B7%9F%E8%B8%AA%E4%B8%8E%E7%B2%97%E7%B3%99%E5%9C%B0%E5%BD%A2.md?plain=1#L1267)
- [robot_lab 场景配置](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E4%BB%8Erobot_lab%E5%BC%80%E5%A7%8B%E7%9A%84Isaaclab%E6%95%99%E7%A8%8B/%E4%BB%8Erobot_lab%E5%BC%80%E5%A7%8B%E7%9A%84Isaaclab%E6%95%99%E7%A8%8B.md?plain=1#L280)
- [robot_lab 开源项目](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/development-tools/robot-lab.md)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
