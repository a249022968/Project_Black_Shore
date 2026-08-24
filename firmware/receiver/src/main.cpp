#include <Arduino.h>

#include <cstddef>
#include <cstdint>

#include "black_shore/protocol.hpp"

namespace protocol = black_shore::protocol;

namespace {

constexpr std::uint8_t kCanonicalMinimalFrame[] = {
    0x42, 0x53, 0x48, 0x31, 0x01, 0x01, 0x00, 0x04,
    0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x11, 0x22, 0x33,
    0x44, 0x55, 0x66, 0x77, 0x88, 0x99, 0xAA, 0xBB,
    0xCC, 0xDD, 0xEE, 0xFF, 0x01, 0x00, 0x00, 0x00,
    0x91, 0x03, 0x65, 0x1D,
};

void print_transmitter_id(const std::array<std::uint8_t, 16>& id) {
    for (const std::uint8_t byte : id) {
        Serial.printf("%02x", byte);
    }
    Serial.println();
}

}  // namespace

void setup() {
    Serial.begin(115200);
    delay(250);

    // P0 从已知固定向量验证解码路径；真实采样和同步搜索属于 P1。
    const protocol::DecodeResult decoded = protocol::decode_frame(
        kCanonicalMinimalFrame, sizeof(kCanonicalMinimalFrame));
    if (!decoded) {
        Serial.printf(
            "decode failed / 解码失败: %s\n",
            protocol::error_message(decoded.error));
        return;
    }

    Serial.println(
        "Project Black Shore receiver protocol demo / 接收端协议演示:");
    Serial.printf("sequence=%lu\n", static_cast<unsigned long>(decoded.frame.sequence));
    Serial.print("transmitter_id=");
    print_transmitter_id(decoded.frame.transmitter_id);
}

void loop() {
    // 数字输入、边沿环形缓冲和 Manchester 解码将在 P1 以非阻塞方式加入。
    delay(1000);
}
