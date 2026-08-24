# Architecture / 架构

P0 consists of one byte-level protocol specification, two interoperable implementations, and shared fixed vectors. Firmware consumes `protocol/cpp` directly through PlatformIO `lib_extra_dirs`; host tools use `tools.black_shore_protocol`. The P1 optical physical layer may only consume or produce complete frames and must not change the Protocol v1 byte layout.

P0 由一份字节级协议规范、两个互操作实现和共享固定向量组成。固件通过 PlatformIO 的 `lib_extra_dirs` 直接使用 `protocol/cpp`，主机工具使用 `tools.black_shore_protocol`。P1 的光学物理层只能消费或产生完整协议帧，不改变 Protocol v1 的字节布局。
