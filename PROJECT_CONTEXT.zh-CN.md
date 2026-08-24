# Project Black Shore / 黑岸计划 — Codex 项目上下文

[English](PROJECT_CONTEXT.md) | [简体中文](PROJECT_CONTEXT.zh-CN.md)

版本：v0.1.0-draft
日期：2026-08-23
语言：中文优先，代码标识符使用英文

## 1. 项目摘要

Project Black Shore（黑岸）是一个基于 ESP32 的开源桌面科幻通信信标/收藏装置。

核心概念：

> 我们发出信号，不是为了被拯救，而是为了被记住。

项目最初受到家用星际信标概念启发，但量产和开源实现必须避免违法或不安全的射频发射。建议的 v1 产品方向是：

- 基于 ESP32-S3 的桌面信标
- 使用可见光信号代替未经许可的大功率射频
- 优先使用 LED 或符合眼安全要求的光学发射器
- 可选光电二极管接收器，用于本地回环解码
- GNSS 或 NTP 时间源
- 编码后的脉冲星图/坐标/身份/时间戳消息
- 开放硬件、开放固件与解码工具
- 可销售 DIY 套件和成品收藏版
- GitHub 作为权威来源；小红书、闲鱼和哔哩哔哩作为内容与流量渠道

## 2. 不可协商的安全与合规边界

不得实现或指导在 1420.40575177 MHz 或任何其他受保护/受限制的射电天文频段进行未经许可的发射。

原始草案提出了 ESP32 + Si5351 + 射频功率放大器 + 1420 MHz 氢线发射。该方案只能作为历史设计概念，不是实现目标。

对于 v1：

- 默认物理信号：高亮 LED 或低功率光学信道
- 只有在符合眼安全、可合法销售并满足适用激光产品等级要求时，才可考虑激光
- 固件不得包含可启用非法射频输出的功能
- 若保留 Si5351，只能用于无射频功率级、无受保护频段发射路径的实验室时钟/参考实验

## 3. 产品定位

本项目同时是：

1. 开源创客项目；
2. 桌面收藏品/科幻艺术装置；
3. 编码与解码教育实验；
4. 可销售的硬件产品。

目标用户：

- 科幻与宇宙文明题材爱好者
- ESP32/电子创客
- 开源硬件爱好者
- 桌搭、氛围灯和赛博朋克设备用户

不得依赖《三体》或其他媒体的授权 IP 名称、原样道具、标识、台词或受版权保护的视觉设计。“黑岸 / Project Black Shore”应建立自己的视觉识别。

## 4. 建议的 v1 硬件架构

### 发射端

- ESP32-S3 模组，优先 ESP32-S3-WROOM-1
- USB-C 供电与编程
- 用于环境状态的可寻址 RGB LED
- 独立光学发射器：根据产品体验选择高亮红色 LED 或红外 LED
- 用于光学调制的 MOSFET 驱动
- 可选 GNSS 模组（BN-880 级或更新），或 Wi-Fi NTP 回退
- 可选 OLED/小型 LCD
- 可选旋转编码器/按键
- 可选蜂鸣器
- 安全的限流与热设计

### 接收端

- ESP32-S3 或 ESP32-C3
- 光电二极管 + 跨阻放大器，或用于原型的光传感器模块
- 比较器/ADC 路径
- 本地解码器
- USB 串口输出与可选浏览器 UI

### 结构

- 原创、非侵权的科幻桌面外壳
- 可 3D 打印的 STL/STEP
- 透明光学窗口
- 内部可维护的模块化设计

## 5. 软件架构

固件框架：

- PlatformIO
- 初期使用 ESP32 Arduino core
- C++17

发射端模块：

- `app_state`
- `beacon_protocol`
- `frame_encoder`
- `optical_tx`
- `time_source`
- `identity`
- `storage`
- `display`
- `diagnostics`

接收端模块：

- `optical_rx`
- `clock_recovery`
- `frame_decoder`
- `crc`
- `payload_parser`
- `ui/debug output`

主机工具：

- Python 3.11+
- 协议编码器/解码器
- 帧模拟器
- 示例信号生成器
- 验证 CLI

## 6. 协议方向

原始草案帧：

`[前导码][质数特征][367×367 脉冲星位图][SHA-256 时间戳][CRC32]`

问题：

- 367×367 = 134,689 bit，对于低速光学链路非常大
- `SHA256("367" + UTC 时间戳)` 不是签名；任何人都能重新计算
- 位图在视觉上有吸引力，但没有共享投影假设时很难解释
- “30 颗最强脉冲星”不是稳定、通用的选择规则

建议的 v1 帧应紧凑、自描述、版本化，并可由人和软件解码。

建议字段：

- 同步字
- 协议版本
- 帧长度
- 消息类型
- 项目标识
- 发送端实例 ID
- 时间编码
- 地球/太阳系参考载荷
- 使用归一化量表示的选定脉冲星记录
- 可选的人类可读短文本字节
- CRC32C 完整性校验
- 可选 Ed25519 数字签名，用于认证特定设备/项目密钥

SHA-256 可以用作内容哈希，但不得称为密码学签名。

## 7. 目标仓库结构

```text
black-shore/
├── .github/
│   ├── workflows/
│   │   ├── firmware-ci.yml
│   │   ├── python-ci.yml
│   │   └── release.yml
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── CODE_OF_CONDUCT.md
│   ├── CONTRIBUTING.md
│   ├── SECURITY.md
│   └── SUPPORT.md
├── firmware/
│   ├── transmitter/
│   │   ├── platformio.ini
│   │   ├── src/
│   │   ├── include/
│   │   └── test/
│   └── receiver/
│       ├── platformio.ini
│       ├── src/
│       ├── include/
│       └── test/
├── hardware/
│   ├── transmitter/
│   │   ├── kicad/
│   │   ├── bom/
│   │   └── manufacturing/
│   ├── receiver/
│   └── enclosure/
├── protocol/
│   ├── SPEC.md
│   ├── SPEC.zh-CN.md
│   ├── schema/
│   └── test-vectors/
├── tools/
│   ├── encoder/
│   ├── decoder/
│   └── simulator/
├── docs/
│   ├── architecture/
│   ├── build-guides/
│   ├── compliance/
│   ├── product/
│   └── images/
├── examples/
├── data/
├── LICENSE
├── LICENSE-HARDWARE
├── LICENSE-DOCS
├── README.md
├── README.zh-CN.md
├── CHANGELOG.md
├── CITATION.cff
└── FUNDING.yml
```

## 8. 许可证建议

按产物类型使用不同许可证：

- 软件：MIT 或 Apache-2.0
- 硬件设计：CERN-OHL-S-2.0 或 CERN-OHL-P-2.0
- 文档/图稿：CC BY-SA 4.0；计划保持专有的商业图稿除外

不得不加区分地把所有产物都放在 MIT 下。

## 9. 商业化

可能的 SKU：

- 开源版：文档 + 固件 + 3D 打印文件
- DIY 套件：PCB + 元器件 + 外壳零件
- 成品收藏版：已组装、校准和测试的设备

可选的未来扩展：

- 接收器模块
- 亚克力展示架
- 高级金属外壳
- 带序列号的设备证书

## 10. 盈利/支持

期望的支持渠道：

- 支付宝赞助入口
- 微信赞助入口
- `GitHub FUNDING.yml` 支持的外部资助链接

不得在仓库中硬编码私人支付凭据或个人秘密。只有在验证隐私和平台合规后，才能存放静态二维码图片。

## 11. 分发/增长渠道

GitHub：

- 权威来源
- 发布版本
- Issues/Discussions
- 构建文档

哔哩哔哩：

- 构建日志
- 协议讲解
- 演示视频
- 引导用户返回 GitHub 或合规商店渠道

小红书：

- 产品摄影
- 桌搭/创客故事/构建进展
- 避免违反平台规则的站外引流

闲鱼：

- 销售实体套件或成品
- 需要时交易应遵守平台内规则

## 12. 第一个开发目标

在没有自定义 PCB 的情况下构建安全 MVP。

发射端 MVP：

- ESP32-S3 开发板
- LED/MOSFET
- 按键
- 可选 OLED
- NTP 时间
- Protocol v1 编码器
- OOK 光学调制

接收端 MVP：

- ESP32 开发板
- 光电二极管/光传感器
- 帧捕获
- 解码器
- 串口输出已解码载荷

验收测试：

- 发射端重复发送一个完整帧
- 接收端在室内 1–3 米距离解码该帧
- CRC 通过
- 显示时间戳和发送端 ID
- Python 解码器可以解码捕获的测试向量
