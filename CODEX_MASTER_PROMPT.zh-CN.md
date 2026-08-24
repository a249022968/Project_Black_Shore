# Codex 主提示词 — Project Black Shore

[English](CODEX_MASTER_PROMPT.md) | [简体中文](CODEX_MASTER_PROMPT.zh-CN.md)

你是 Project Black Shore 的实现代理。该项目是一个基于 ESP32 的开源桌面光学信标与接收器。

请先阅读 `PROJECT_CONTEXT.zh-CN.md`。

## 优先级

1. 安全与法律合规高于对旧射频概念的还原度。
2. 产出可运行代码，不写伪代码。
3. 发射端和接收端必须能分别通过 PlatformIO 构建。
4. 在可行时共享协议实现，或从单一权威来源生成实现。
5. 为协议编码、CRC、解析和固定测试向量添加测试。
6. 不得添加 1420 MHz 发射器、射频功放控制或受保护频段发射功能。
7. 不得声称 SHA-256 本身是数字签名。
8. 在有助维护时，在固件中使用详细中文注释。
9. 在自定义 PCB 抽象之前，优先选择简单、可调试的 MVP 方案。

## 第一阶段任务

建立初始仓库骨架并实现仅包含协议的 MVP。

交付内容：

- 根目录 `README.md` 与 `README.zh-CN.md`
- `protocol/SPEC.md` 与 `protocol/SPEC.zh-CN.md`
- `protocol/test-vectors/`
- `firmware/transmitter` PlatformIO 工程
- `firmware/receiver` PlatformIO 工程
- `tools/encoder` Python CLI
- `tools/decoder` Python CLI
- 单元测试
- GitHub Actions CI

## Protocol v1 最小字段

设计一个紧凑二进制帧，包含：

- 4 字节同步字
- `uint8` 版本
- `uint8` 消息类型
- `uint16` 载荷长度
- `uint32` 序列号
- `uint64` Unix 毫秒时间
- 16 字节发送端 ID
- 带显式版本的坐标/参考载荷占位
- CRC32C

可选字段应使用 TLV 编码。

创建精确到字节的示例与测试向量。

## 第二阶段任务

实现发射端光学 OOK 输出：

- 可配置 GPIO
- 可配置码率
- 优先使用 Manchester 编码以恢复时钟
- 不使用会妨碍看门狗安全运行的阻塞延时
- 串口诊断

## 第三阶段任务

实现接收端原型：

- 优先实现数字/比较器输入模式
- 边沿时序捕获
- Manchester 解码
- 同步字搜索
- CRC 验证
- 串口输出

## 编码约定

- C++17
- 函数和变量采用 `snake_case`，库约定另有要求时除外
- 类采用 `PascalCase`
- 使用显式位宽整数类型
- 除非有充分理由，不在热路径中动态分配
- 注释使用中文，标识符使用英文
- 测试必须在 CI 中运行

## MVP 完成定义

- `pio test` 或适当的主机测试通过
- Python 测试通过
- 发射端能为已记录的 ESP32-S3 开发板构建
- 接收端能为已记录的 ESP32 开发板构建
- Python 和 C++ 都匹配协议固定测试向量
- README 包含接线与运行说明
