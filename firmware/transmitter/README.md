# Transmitter Firmware / 发射端固件（P0）

Target: Espressif ESP32-S3-DevKitC-1 (`esp32-s3-devkitc-1`).

P0 only constructs one Protocol v1 frame and prints it as hexadecimal at 115200 baud. It does not switch a modulation GPIO. Build with:

```bash
pio run -d firmware/transmitter
```

LED/MOSFET optical wiring and non-blocking OOK/Manchester output will be implemented in P1.

目标板：Espressif ESP32-S3-DevKitC-1（`esp32-s3-devkitc-1`）。

P0 只构造一个 Protocol v1 帧并通过 115200 baud 串口输出十六进制，不切换任何调制 GPIO。构建命令同上。

光学 LED/MOSFET 接线与非阻塞 OOK/Manchester 输出将在 P1 实现。
