# Project Black Shore / 黑岸计划

[English](README.md) | [简体中文](README.zh-CN.md)

> 我们发出信号，不是为了被拯救，而是为了被记住。

Project Black Shore 是一个基于 ESP32 的开源桌面光学信标与接收器。项目把科幻通信装置做成安全、可复现的可见光或低功率红外实验平台；不会实现受保护频段的射频发射或射频功放控制。

当前版本完成 P0：Git 仓库骨架、Protocol v1、Python 编解码工具、可复用 C++17 协议库、规范化测试向量和持续集成。光学 OOK、Manchester 编码和真实 GPIO 输入输出属于 P1，当前固件只通过串口演示协议帧编解码。

## 仓库结构

```text
firmware/           独立的 transmitter / receiver PlatformIO 工程
protocol/           Protocol v1 规范、C++17 库和跨语言测试向量
tools/              Python 编码器、解码器和后续模拟器入口
tests/python/       Python 单元测试与规范向量验证
hardware/           发射端、接收端和外壳设计占位目录
docs/               架构、构建、合规与产品文档
.github/workflows/  Python、C++ 主机测试和 ESP32 固件构建 CI
```

协议的字节级权威来源是[英文规范](protocol/SPEC.md)及其[简体中文版](protocol/SPEC.zh-CN.md)。Python 和 C++ 实现都必须通过 [`protocol/test-vectors/v1.json`](protocol/test-vectors/v1.json) 中的同一组固定字节向量。

## 快速开始

要求 Python 3.11+。Python 实现不依赖第三方运行时库。

```bash
python -m unittest discover -s tests/python -v

python -m tools.encoder \
  --sequence 42 \
  --unix-time-ms 1787467200123 \
  --transmitter-id 00112233445566778899aabbccddeeff \
  --project-name black-shore \
  --text "记住我们"

python -m tools.decoder 425348310101000400000001000000000000000000112233445566778899aabbccddeeff010000009103651d
```

编码器默认向标准输出写一行十六进制；使用 `--output frame.bin` 可写二进制文件。解码器可接收十六进制字符串或二进制文件路径，并输出 JSON。完整参数见 `python -m tools.encoder --help` 和 `python -m tools.decoder --help`。

## C++ 主机测试

要求 CMake 3.20+ 和支持 C++17 的编译器：

```bash
cmake -S . -B build -DBLACK_SHORE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build --output-on-failure
```

主机测试直接读取仓库中的规范化 JSON 向量，因此 Python/C++ 的任何字节级差异都会导致 CI 失败。

## PlatformIO 固件骨架

要求 PlatformIO Core。发射端目标板为 `esp32-s3-devkitc-1`，接收端目标板为 `esp32-c3-devkitm-1`：

```bash
pio run -d firmware/transmitter
pio run -d firmware/receiver
```

P0 不驱动外部 LED、MOSFET 或传感器，因此无需外部接线；只需用 USB 连接对应开发板。以 115200 baud 打开串口后，发射端会打印一个 Protocol v1 示例帧，接收端会解析内置的规范向量。真实光学接线将在 P1 文档中定义。

## 协议摘要

所有多字节整数使用网络字节序（大端）。一帧由 4 字节同步字、其余 32 字节固定头、版本化载荷和 4 字节 CRC32C 组成。可选字段使用 TLV；CRC32C 覆盖从 `version` 到载荷末尾的字节，精确布局见协议规范。

## 安全与合规

> **安全声明：**Project Black Shore 是用于实验和教育的开源原型，不是已经通过认证的消费产品，也不得用于安全关键系统。P0 不驱动任何外部光学硬件。给后续硬件版本上电前，必须独立核查原理图、极性、限流、元器件额定值、绝缘和热行为。不得直视高亮或红外发射器；除非完整产品已经按照适用的眼安全要求完成设计、分级、标识和测试，否则不得擅自改用激光。只能在当地法律允许的场所和方式下运行本项目。贡献者和使用者不得加入受保护频段射频发射、射频功放控制，或绕过电气、光学及监管保护措施的机制。

- 禁止实现或指导未经许可的 `1420.40575177 MHz` 或其他受保护频段发射。
- 默认物理信道是带限流和合规驱动的 LED；任何激光方案必须满足适用的眼安全和产品法规。
- CRC32C 只用于检错，不提供真实性；SHA-256 哈希也不是数字签名。设备身份认证如有需要将在后续版本评估 Ed25519。

安全问题请参阅 [SECURITY.md](.github/SECURITY.md)，贡献流程见 [CONTRIBUTING.md](.github/CONTRIBUTING.md)。

## 宇宙接触安全声明

Project Black Shore 是教育、艺术与本地光学通信实验，不是主动发起外星接触的系统。在得到独立科学验证前，不应把本设备产生的任何观测结果视为外星智慧存在的证据。

如果设备似乎接收到无法解释的信号，或者你遇到自认为可能来自地外的未知物体、物质或实体：

1. 立即停止信标及其他主动发射。不要自行回复、提高功率、改变频率或发送自己的精确位置。
2. 保持安全距离。不要触摸、开启、移动、闻、尝、通电、连接未知物体或物质，也不要把它带入室内。避免直接光学暴露，并把潜在的生物、化学、电气、热和辐射风险都视为未知。
3. 优先保护人员。如果出现受伤、污染、异常发热、气味、光、声音、辐射或电气活动迹象，应离开现场；存在即时危险时联系当地应急部门。
4. 在不靠近的前提下保留证据。记录时间、位置、仪器设置、原始采集数据、校验和、照片及目击情况。保持原始文件不变，并明确区分直接观测与个人解释。
5. 寻求有资质的天文台、大学、科研机构或相关公共部门进行独立验证。不要仅依赖单台设备、单个人、社交媒体内容或 AI 生成的解释。
6. 在完成安全评估和独立验证前，不要公开精确坐标、个人信息或耸动结论。沟通时应明确说明不确定性，也不要鼓励他人前往现场。
7. 遵守当地法律、应急指令、实验室生物安全规范，以及有权科学和公共卫生机构的指导。不要自行尝试捕获、收容、运输、谈判或开展医学实验。

无论异常事件最终由什么原因造成，以上预防措施都适用。它们是本项目的保守建议，不能替代应急、医疗、公共卫生、行星保护或法律专业意见。

## 交流与合作

Project Black Shore 因真诚交流与务实合作而不断成长。我们欢迎创客、工程师、研究者、设计师、科普创作者，以及每一位仍对宇宙保持好奇的人。如果你对安全光学通信、ESP32 硬件、协议设计、接收实验、开源文档、原创科幻设计或外星文明科普感兴趣，欢迎与我们联系。

一次好的合作，可以从一项小测试、一次认真审阅、一份可复现的观测，或一个新的问题开始。我们希望连接不同领域的伙伴，把想象变成可以验证的工程，也以开放、耐心和尊重证据的方式共同探索未知。

请扫描下方微信二维码，并在好友申请中注明 **“Project Black Shore + 简短自我介绍 + 希望交流或合作的主题”**，方便了解来意。

如果需要发送较完整的合作方案、技术报告、研究讨论、媒体采访或项目计划，也可以邮件联系 **[249022968@163.com](mailto:249022968@163.com)**。建议使用 **`[Project Black Shore] 主题`** 作为邮件标题，并附上简短的自我介绍。我们珍视认真构思的想法、可复现的结果，也欢迎真诚而开放的问题。

![Project Black Shore 微信交流二维码](docs/images/wechat-contact.jpg)

> 请勿发送密码、API 密钥、设备私钥、所在单位的机密信息，或你无权分享的第三方材料。该联系方式不承诺即时回复、商业合作或接受所有提案；无关广告与群发推广可能不会得到回复。

## 支持这场探索

每一份打赏，都是对好奇心、开源精神与认真工程实践的一份信任。你的支持将帮助 Project Black Shore 持续开放协议、固件、实验和文档，也让我们能投入更多时间，以安全的光学通信、可复现的实验和理性的科学讨论，探索外星文明存在的可能性。

感谢你让这一束微小的信号走得更远。无论人类最终能否等到来自群星的回答，我们共同积累的知识、工具与社区，本身就让这段旅程值得继续。

![支付宝打赏二维码](docs/images/alipay-support.jpg)

> 打赏完全自愿，不构成商品购买，不改变项目的开源许可证，不承诺探索结果，也不换取功能或技术支持的优先权。付款前请在支付宝中核对收款方信息。

## 许可证

- 软件：Apache License 2.0，见 [LICENSE](LICENSE)。
- 硬件设计：CERN Open Hardware Licence Version 2 - Strongly Reciprocal，见 [LICENSE-HARDWARE](LICENSE-HARDWARE)。
- 文档与原创图稿：Creative Commons Attribution-ShareAlike 4.0 International，见 [LICENSE-DOCS](LICENSE-DOCS)。

第三方素材须保留其自身许可。项目名称、商标和品牌识别不因上述许可自动授权。
