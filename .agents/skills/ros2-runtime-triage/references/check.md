# ROS 2 通信与时序排障的离线输入

每次取一对 publisher 和 subscriber。topic 用解析重映射后的全名，type 为完整消息类型，domain 为整数，clock 是统一的时间域标识。reliability 取 best_effort 或 reliable，durability 取 volatile 或 transient_local。可选 tf 给整条动态变换链可查询的起点、终点、请求时刻，单位秒。cycles_ms 是实测周期列表，budget_ms 为项目周期上限。

检查两种 QoS 的提供与请求关系。发布端 best_effort 无法满足订阅端 reliable，反向可以满足这项要求。时钟不一致时不比较 TF 窗口。unknown 表示未确认，场景还可能受 deadline、liveliness、网络发现、类型哈希、静态变换等影响。示例可把发布端改成 best_effort 观察冲突。 动态 TF 缓存的交集为空时，起点大于终点，将单独报告 tf_no_overlap。

## 工程数据补充说明

只有顶层 qos_encoding 取 rmw_numeric 时才解码整数。按 [ROS 2 Humble RMW 枚举](https://github.com/ros2/rmw/blob/humble/rmw/include/rmw/types.h)，reliability 的 1、2 分别对应 reliable、best_effort，durability 的 1、2 分别对应 transient_local、volatile。允许另一端使用字符串。默认值、未知枚举、布尔值与未声明编码的数字保留 unknown。qos 给解码后的 offered 和 requested。该判断不能证明实时发现与数据传输。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [ROS 2 QoS](https://docs.vulcanexus.org/en/jazzy/ros2_documentation/source/Concepts/Intermediate/About-Quality-of-Service-Settings.html)
- [CLI 症状排查](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/50_ROS2%E5%B7%A5%E7%A8%8B%E5%8C%96/50_CLI%E8%B0%83%E8%AF%95%E4%B8%8E%E6%80%A7%E8%83%BD%E5%B7%A5%E5%85%B7.md?plain=1#L1240)
- [TF2 调试](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/50_ROS2%E5%B7%A5%E7%A8%8B%E5%8C%96/50_CLI%E8%B0%83%E8%AF%95%E4%B8%8E%E6%80%A7%E8%83%BD%E5%B7%A5%E5%85%B7.md?plain=1#L820)
- [硬件集成排障](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/50_ROS2%E5%B7%A5%E7%A8%8B%E5%8C%96/40_%E7%A1%AC%E4%BB%B6%E9%9B%86%E6%88%90%E4%B8%8ERL%E9%83%A8%E7%BD%B2.md?plain=1#L1499)
- [实时测量](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/60_%E8%A7%84%E6%8E%A7%E5%85%AC%E5%85%B1%E5%B7%A5%E7%A8%8B%E5%9F%BA%E7%A1%80/20_%E5%AE%9E%E6%97%B6Linux%E4%B8%8E%E5%AE%89%E5%85%A8%E7%BC%96%E7%A8%8B.md?plain=1#L1712)
- [回放测试](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/60_%E8%A7%84%E6%8E%A7%E5%85%AC%E5%85%B1%E5%B7%A5%E7%A8%8B%E5%9F%BA%E7%A1%80/80_%E6%B5%8B%E8%AF%95%E4%B8%8E%E8%B0%83%E8%AF%95%E5%9F%BA%E7%A1%80%E8%AE%BE%E6%96%BD.md?plain=1#L209)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
