#include "black_shore/protocol.hpp"

#include <algorithm>
#include <limits>
#include <utility>

namespace black_shore::protocol {
namespace {

void append_u16(std::vector<std::uint8_t>& output, std::uint16_t value) {
    output.push_back(static_cast<std::uint8_t>((value >> 8U) & 0xFFU));
    output.push_back(static_cast<std::uint8_t>(value & 0xFFU));
}

void append_u32(std::vector<std::uint8_t>& output, std::uint32_t value) {
    for (int shift = 24; shift >= 0; shift -= 8) {
        output.push_back(static_cast<std::uint8_t>((value >> shift) & 0xFFU));
    }
}

void append_u64(std::vector<std::uint8_t>& output, std::uint64_t value) {
    for (int shift = 56; shift >= 0; shift -= 8) {
        output.push_back(static_cast<std::uint8_t>((value >> shift) & 0xFFU));
    }
}

std::uint16_t read_u16(const std::uint8_t* data) {
    return static_cast<std::uint16_t>(
        (static_cast<std::uint16_t>(data[0]) << 8U) |
        static_cast<std::uint16_t>(data[1]));
}

std::uint32_t read_u32(const std::uint8_t* data) {
    std::uint32_t value = 0;
    for (std::size_t index = 0; index < 4; ++index) {
        value = (value << 8U) | data[index];
    }
    return value;
}

std::uint64_t read_u64(const std::uint8_t* data) {
    std::uint64_t value = 0;
    for (std::size_t index = 0; index < 8; ++index) {
        value = (value << 8U) | data[index];
    }
    return value;
}

}  // namespace

std::uint32_t crc32c(const std::uint8_t* data, std::size_t size) {
    std::uint32_t crc = 0xFFFFFFFFU;
    for (std::size_t index = 0; index < size; ++index) {
        crc ^= data[index];
        for (std::uint8_t bit = 0; bit < 8; ++bit) {
            const std::uint32_t mask = 0U - (crc & 1U);
            crc = (crc >> 1U) ^ (0x82F63B78U & mask);
        }
    }
    return crc ^ 0xFFFFFFFFU;
}

EncodeResult encode_frame(const Frame& frame) {
    if (frame.version != kProtocolVersion) {
        return {ErrorCode::kUnsupportedProtocolVersion, {}};
    }
    if (frame.payload.version != kPayloadVersion) {
        return {ErrorCode::kUnsupportedPayloadVersion, {}};
    }

    std::size_t payload_size = kMinimumPayloadSize;
    for (const Tlv& tlv : frame.payload.tlvs) {
        if (tlv.value.size() > std::numeric_limits<std::uint16_t>::max()) {
            return {ErrorCode::kTlvValueTooLarge, {}};
        }
        if (3U + tlv.value.size() > kMaximumPayloadSize - payload_size) {
            return {ErrorCode::kPayloadTooLarge, {}};
        }
        payload_size += 3U + tlv.value.size();
    }

    std::vector<std::uint8_t> output;
    output.reserve(kHeaderSize + payload_size + kCrcSize);
    output.insert(output.end(), kSyncWord.begin(), kSyncWord.end());
    output.push_back(frame.version);
    output.push_back(frame.message_type);
    append_u16(output, static_cast<std::uint16_t>(payload_size));
    append_u32(output, frame.sequence);
    append_u64(output, frame.unix_time_ms);
    output.insert(
        output.end(), frame.transmitter_id.begin(), frame.transmitter_id.end());

    // 载荷保留字节固定写零，避免未初始化数据进入线上格式。
    output.push_back(frame.payload.version);
    output.push_back(frame.payload.reference_frame);
    output.push_back(frame.payload.coordinate_format);
    output.push_back(0);
    for (const Tlv& tlv : frame.payload.tlvs) {
        output.push_back(tlv.type);
        append_u16(output, static_cast<std::uint16_t>(tlv.value.size()));
        output.insert(output.end(), tlv.value.begin(), tlv.value.end());
    }

    const std::uint32_t checksum =
        crc32c(output.data() + kSyncWord.size(), output.size() - kSyncWord.size());
    append_u32(output, checksum);
    return {ErrorCode::kNone, std::move(output)};
}

DecodeResult decode_frame(const std::uint8_t* data, std::size_t size) {
    if (data == nullptr || size < kHeaderSize + kCrcSize) {
        return {ErrorCode::kInputTooShort, {}};
    }
    if (!std::equal(kSyncWord.begin(), kSyncWord.end(), data)) {
        return {ErrorCode::kInvalidSync, {}};
    }
    if (data[4] != kProtocolVersion) {
        return {ErrorCode::kUnsupportedProtocolVersion, {}};
    }

    const std::size_t payload_size = read_u16(data + 6);
    if (payload_size < kMinimumPayloadSize) {
        return {ErrorCode::kPayloadTooShort, {}};
    }
    const std::size_t expected_size = kHeaderSize + payload_size + kCrcSize;
    if (size != expected_size) {
        return {ErrorCode::kLengthMismatch, {}};
    }

    const std::size_t payload_end = kHeaderSize + payload_size;
    const std::uint32_t stored_checksum = read_u32(data + payload_end);
    const std::uint32_t computed_checksum =
        crc32c(data + kSyncWord.size(), payload_end - kSyncWord.size());
    if (stored_checksum != computed_checksum) {
        return {ErrorCode::kCrcMismatch, {}};
    }
    if (data[kHeaderSize] != kPayloadVersion) {
        return {ErrorCode::kUnsupportedPayloadVersion, {}};
    }
    if (data[kHeaderSize + 3] != 0) {
        return {ErrorCode::kReservedByteNotZero, {}};
    }

    Frame frame;
    frame.version = data[4];
    frame.message_type = data[5];
    frame.sequence = read_u32(data + 8);
    frame.unix_time_ms = read_u64(data + 12);
    std::copy_n(data + 20, frame.transmitter_id.size(), frame.transmitter_id.begin());
    frame.payload.version = data[kHeaderSize];
    frame.payload.reference_frame = data[kHeaderSize + 1];
    frame.payload.coordinate_format = data[kHeaderSize + 2];

    std::size_t offset = kHeaderSize + kMinimumPayloadSize;
    while (offset < payload_end) {
        if (payload_end - offset < 3) {
            return {ErrorCode::kTruncatedTlv, {}};
        }
        const std::uint8_t type = data[offset];
        const std::size_t value_size = read_u16(data + offset + 1);
        offset += 3;
        if (value_size > payload_end - offset) {
            return {ErrorCode::kTruncatedTlv, {}};
        }
        Tlv tlv;
        tlv.type = type;
        tlv.value.assign(data + offset, data + offset + value_size);
        frame.payload.tlvs.push_back(std::move(tlv));
        offset += value_size;
    }

    return {ErrorCode::kNone, std::move(frame)};
}

const char* error_message(ErrorCode error) {
    switch (error) {
        case ErrorCode::kNone:
            return "ok";
        case ErrorCode::kInputTooShort:
            return "input is too short";
        case ErrorCode::kInvalidSync:
            return "invalid sync word";
        case ErrorCode::kUnsupportedProtocolVersion:
            return "unsupported protocol version";
        case ErrorCode::kLengthMismatch:
            return "frame length mismatch";
        case ErrorCode::kPayloadTooShort:
            return "payload is too short";
        case ErrorCode::kCrcMismatch:
            return "CRC32C mismatch";
        case ErrorCode::kUnsupportedPayloadVersion:
            return "unsupported payload version";
        case ErrorCode::kReservedByteNotZero:
            return "payload reserved byte is not zero";
        case ErrorCode::kTruncatedTlv:
            return "truncated TLV";
        case ErrorCode::kPayloadTooLarge:
            return "payload is too large";
        case ErrorCode::kTlvValueTooLarge:
            return "TLV value is too large";
    }
    return "unknown protocol error";
}

}  // namespace black_shore::protocol
