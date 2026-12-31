[← 写作与设计](../../../docs/create.md)　/　设计网站和软件界面　·　[全部分类](../../../README.md)

# 简绘 UI · 用一句话设计轮足机器人手机地面站

用双摇杆控制模拟机器人。切到正视，比较转弯时的左右膝角和轮速。

**自建技能** · `brief-to-ui`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#brief-to-ui) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 要完成的操作、目标设备和可用的模型或参考图 | 支持双摇杆、姿态切换和关节读数的手机控制原型 |

## 在手机上看清转弯时的双腿变化

[打开手机地面站](https://rcfansjohnnyliu.github.io/demos/brief-to-ui/) · [下载离线演示](../../../docs/examples/brief-to-ui-demo.zip) · [查看演示代码](https://github.com/rcfansjohnnyliu/rcfansjohnnyliu.github.io/tree/main/demos/brief-to-ui)

[![左图为双摇杆操控，右图为正视下的关节读数](../../../docs/media/brief-to-ui.jpg)](https://rcfansjohnnyliu.github.io/demos/brief-to-ui/)

我把车速、机身高度和转向放在双摇杆上方。点机身可以切换正视和前斜视，点月亮可以切换外观。左摇杆控制升降和转向，右摇杆控制前后和侧倾。电脑上可以使用 WASD、方向键和空格键。

解压离线演示后打开 `index.html`。在线与离线演示均用模拟读数和预渲染的外观图表示姿态，不向实车发送指令。

点击「演示」，再切到「状态」。右转示例中，右膝约 93°、左膝约 107°，左轮比右轮快。正面看时，画面左边对应机器人的右腿。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#brief-to-ui)选择「下载技能」，解压并保留整个 `brief-to-ui` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `brief-to-ui`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 给轮足机器人做一个手机控制界面，参考 iOS 26，要能看清转弯时双腿的变化。

**随包资料**　[device](references/device.md)

---

[← 返回写作与设计](../../../docs/create.md)　·　[为产品选一套字体、配色和控件样式](../../../guides/create/guide-ui-ux-pro-max/README.md) · [搭建一个可预览的展示网站](../../../guides/create/guide-sites-sites/README.md)
