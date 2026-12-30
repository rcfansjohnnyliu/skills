# 机械臂规划失败定位的离线输入

stages 按一次实际尝试的执行顺序组织，每个 stage 给唯一标识。frame、start_bounds、ik、goal_bounds、collision_free、path、timing 依次表示坐标变换、起始界限、逆解、目标界限、无碰撞、路径和时间参数化是否成功。true 表示有通过证据，false 表示失败，null 或省略表示未知。attached 是附着物名列表，blocking_pairs 只填实际阻塞的碰撞对。

first_observed_failure 按输入阶段和上述检查顺序定位。对分支式任务分候选路径分别运行，缺失的上游证据仍需追查。示例先接近再附着工件抬起。可把抬起阶段 collision_free 改为 false，并填入工件与台面的碰撞对。工具不调用 IK 或碰撞引擎。

## 工程数据补充说明

collision_free 为 false 时可附 first_collision_index 与 waypoints。前者为从 0 开始的首个碰撞采样点索引，后者为正整数总点数。若 101 个采样点中索引 92 首次触碰，不代表连续碰撞恰好发生在该位置。离线固定底座的 IK 与碰撞回放不能验证 MoveIt 的规划场景、执行或时间参数化。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [MoveIt PlanningScene](https://moveit.picknik.ai/main/doc/examples/planning_scene/planning_scene_tutorial.html)
- [M03 逆解插件](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/M03_IK%E6%B1%82%E8%A7%A3%E5%99%A8%E6%B7%B1%E5%BA%A6.md?plain=1#L1617)
- [M04 碰撞管线](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/M04_%E7%A2%B0%E6%92%9E%E6%A3%80%E6%B5%8B.md?plain=1#L1671)
- [M14 任务分段](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/M14_MoveIt2_MTC%E5%B7%A5%E4%B8%9A%E9%9B%86%E6%88%90.md?plain=1#L651)
- [M10 时间参数化](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/M10_%E6%97%B6%E9%97%B4%E5%8F%82%E6%95%B0%E5%8C%96.md?plain=1#L1152)
- [D09 双臂规划组](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/D09_%E5%8F%8C%E8%87%82MoveIt2%E7%B3%BB%E7%BB%9F%E9%9B%86%E6%88%90.md?plain=1#L381)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
