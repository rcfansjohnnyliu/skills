# 足式步态与接触时序复核的离线输入

legs 是唯一腿名。plan 与 observed 按腿列出同一时钟、同一观察区间的边沿，每行给秒数和 on（触地）或 off（离地）。先记录阈值、迟滞、去抖和窗口初态，确保所比较的周期对应。tolerance_s 为时差容差，max_shift_s 为允许按序配对的最大偏移。

工具只配对相同长度、同一事件顺序的序列。偏差为观测减计划。possible_swaps 只表示互为唯一匹配的候选，ambiguous 表示多个计划无法区分。示例可交换 LF、RF 的观测序列。丢边沿、同相腿、周期混淆需保留不确定性，不能自动改接线或腿序。 若窗口内没有边沿，保留该腿并传入空数组，结果标为 no_events。

## 工程数据补充说明

mode 取 observed_only，仅提供 legs、observed，可附 min_interval_s（默认 0，不标记短间隔）。每个通道按 on 到下一个 on 统计周期，对相邻边沿之间完整的 on 或 off 区间给出时长，首尾不闭合区间不推断。短于阈值的区间列为 short_interval。阈值敏感的短脉冲需查原始力波形、采样和去抖，不输出计划误差或腿序推断。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [legged_control](https://github.com/qiayuanl/legged_control)
- [步态切换](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/120_%E6%AD%A5%E6%80%81%E7%AE%A1%E7%90%86%E4%B8%8E%E6%8E%A5%E8%A7%A6%E5%BA%8F%E5%88%97.md?plain=1#L1498)
- [接触检测](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/130_%E8%85%BF%E8%B6%B3%E7%8A%B6%E6%80%81%E4%BC%B0%E8%AE%A1.md?plain=1#L978)
- [滑移检测](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/130_%E8%85%BF%E8%B6%B3%E7%8A%B6%E6%80%81%E4%BC%B0%E8%AE%A1.md?plain=1#L1173)
- [落脚点规划](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/140_%E8%90%BD%E8%84%9A%E7%82%B9%E8%A7%84%E5%88%92%E7%BB%8F%E5%85%B8%E6%96%B9%E6%B3%95.md?plain=1#L67)
- [legged_control 步态管理](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/240_legged_control%E7%B2%BE%E8%AF%BB.md?plain=1#L922)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
