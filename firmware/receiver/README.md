# Receiver Firmware / 接收端固件（P0）

Target: Espressif ESP32-C3-DevKitM-1 (`esp32-c3-devkitm-1`).

P0 only uses the shared C++ library to parse an embedded minimal Protocol v1 vector and prints its fields at 115200 baud. It does not configure a comparator or sensor input. Build with:

```bash
pio run -d firmware/receiver
```

Photodiode/comparator wiring, edge capture, and Manchester decoding will be implemented in P1.

目标板：Espressif ESP32-C3-DevKitM-1（`esp32-c3-devkitm-1`）。

P0 只用共享 C++ 库解析内置的最小 Protocol v1 固定向量并通过 115200 baud 串口显示字段，不配置比较器或传感器输入。构建命令同上。

光电二极管/比较器接线、边沿捕获和 Manchester 解码将在 P1 实现。
