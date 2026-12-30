# 机器人总线、驱动与实时 C++

## 按报文重建时间线

1. 锁定设备型号、固件、通信协议修订版、总线类型和数据率。按 ID、长度、字节序、有符号性、比例、偏置、计数器回卷和单位复核一帧原始值。错误状态码先按协议解释，再决定数据是否有效。
2. 把采样、发送、总线接收、驱动解码、入队、控制读取按序号连接。只有同一时钟或校时误差有界时才相减。将消息年龄、到达间隔、处理耗时分开。时钟失配时先报告同域差值。
3. CAN 估算需考虑仲裁、帧开销、位填充、重发及 CAN FD 两个速率段。EtherCAT 分开检查周期、同步、工作计数器与状态转换。记录驱动丢包、重复、乱序和总线错误计数。
4. 追查实时 C++ 路径上的分配、阻塞锁、日志 I/O、缺页、低优先级持锁和队列积压。核对缓冲区所有权、生产者数量及覆盖策略。保留序号，区分丢样与读取最新值的设计选择。

## 验收样例

消费者每毫秒准时运行却连续读到同一序号。报告周期满足和样本陈旧两件事。使用原捕获文件做离线解码、队列与消费时间对照，标出最坏样本年龄、分位数、超期次数、观测窗口和缺测率。无实时捕获证据时不判定现场总线合格。

## 参考资料

- [总线](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/180_%E8%85%BF%E8%B6%B3%E7%A1%AC%E4%BB%B6%E6%A0%88.md?plain=1#L534)
- [硬件接口](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/M12_ros2_control%E4%B8%8E%E7%A1%AC%E4%BB%B6%E9%A9%B1%E5%8A%A8.md?plain=1#L368)
- [实时路径](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/20_%E5%B9%B6%E5%8F%91%E4%B8%8E%E7%B3%BB%E7%BB%9F%E7%BC%96%E7%A8%8B/40_%E5%AE%9E%E6%97%B6%E7%BA%A6%E6%9D%9F%E4%B8%8E%E9%AB%98%E6%80%A7%E8%83%BD%E6%95%B0%E6%8D%AE%E4%BC%A0%E9%80%92.md?plain=1#L416)
- [ROS 2 实时边界](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/60_%E8%A7%84%E6%8E%A7%E5%85%AC%E5%85%B1%E5%B7%A5%E7%A8%8B%E5%9F%BA%E7%A1%80/20_%E5%AE%9E%E6%97%B6Linux%E4%B8%8E%E5%AE%89%E5%85%A8%E7%BC%96%E7%A8%8B.md?plain=1#L971)

本专题独立整理，选题参考 LocoWiki 及其收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial)。请按原文版本和具体项目核验参数与适用条件。
