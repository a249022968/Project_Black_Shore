#include <Arduino.h>

#include <cstdint>

#include "black_shore/protocol.hpp"

namespace protocol = black_shore::protocol;

namespace {

void print_hex(const std::vector<std::uint8_t>& bytes) {
    for (const std::uint8_t byte : bytes) {
        Serial.printf("%02x", byte);
    }
    Serial.println();
}

protocol::Frame make_demo_frame() {
    protocol::Frame frame;
    frame.message_type = protocol::kMessageTypeBeacon;
    frame.sequence = 1;
    frame.unix_time_ms = 0;  // P1 接入 NTP 前，零明确表示时间未知。
    frame.transmitter_id = {
        0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77,
        0x88, 0x99, 0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF,
    };
    return frame;
}

}  // namespace

void setup() {
    Serial.begin(115200);
    delay(250);

    // P0 仅验证协议库可以在目标板编译和运行；不配置任何光学输出引脚。
    const protocol::EncodeResult encoded = protocol::encode_frame(make_demo_frame());
    if (!encoded) {
        Serial.printf(
            "encode failed / 编码失败: %s\n",
            protocol::error_message(encoded.error));
        return;
    }
    Serial.println(
        "Project Black Shore transmitter protocol demo / 发射端协议演示:");
    print_hex(encoded.bytes);
}

void loop() {
    // 光学帧调度属于 P1，P0 保持空闲并让出 CPU。
    delay(1000);
}
