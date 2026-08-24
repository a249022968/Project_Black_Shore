#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace black_shore::protocol {

inline constexpr std::array<std::uint8_t, 4> kSyncWord{{0x42, 0x53, 0x48, 0x31}};
inline constexpr std::uint8_t kProtocolVersion = 1;
inline constexpr std::uint8_t kPayloadVersion = 1;
inline constexpr std::size_t kHeaderSize = 36;
inline constexpr std::size_t kCrcSize = 4;
inline constexpr std::size_t kMinimumPayloadSize = 4;
inline constexpr std::size_t kMinimumFrameSize =
    kHeaderSize + kMinimumPayloadSize + kCrcSize;
inline constexpr std::size_t kMaximumPayloadSize = 0xFFFF;

inline constexpr std::uint8_t kMessageTypeBeacon = 0x01;
inline constexpr std::uint8_t kMessageTypeStatus = 0x02;
inline constexpr std::uint8_t kReferenceFrameUnspecified = 0x00;
inline constexpr std::uint8_t kReferenceFrameSolarSystemBarycentric = 0x01;
inline constexpr std::uint8_t kCoordinateFormatNone = 0x00;
inline constexpr std::uint8_t kTlvProjectName = 0x01;
inline constexpr std::uint8_t kTlvShortText = 0x02;
inline constexpr std::uint8_t kTlvCoordinateData = 0x10;
inline constexpr std::uint8_t kTlvReferenceData = 0x11;

enum class ErrorCode : std::uint8_t {
    kNone = 0,
    kInputTooShort,
    kInvalidSync,
    kUnsupportedProtocolVersion,
    kLengthMismatch,
    kPayloadTooShort,
    kCrcMismatch,
    kUnsupportedPayloadVersion,
    kReservedByteNotZero,
    kTruncatedTlv,
    kPayloadTooLarge,
    kTlvValueTooLarge,
};

struct Tlv {
    std::uint8_t type{0};
    std::vector<std::uint8_t> value{};

    bool operator==(const Tlv& other) const {
        return type == other.type && value == other.value;
    }
};

struct Payload {
    std::uint8_t version{kPayloadVersion};
    std::uint8_t reference_frame{kReferenceFrameUnspecified};
    std::uint8_t coordinate_format{kCoordinateFormatNone};
    std::vector<Tlv> tlvs{};

    bool operator==(const Payload& other) const {
        return version == other.version &&
               reference_frame == other.reference_frame &&
               coordinate_format == other.coordinate_format && tlvs == other.tlvs;
    }
};

struct Frame {
    std::uint8_t version{kProtocolVersion};
    std::uint8_t message_type{kMessageTypeBeacon};
    std::uint32_t sequence{0};
    std::uint64_t unix_time_ms{0};
    std::array<std::uint8_t, 16> transmitter_id{};
    Payload payload{};

    bool operator==(const Frame& other) const {
        return version == other.version && message_type == other.message_type &&
               sequence == other.sequence && unix_time_ms == other.unix_time_ms &&
               transmitter_id == other.transmitter_id && payload == other.payload;
    }
};

struct EncodeResult {
    ErrorCode error{ErrorCode::kNone};
    std::vector<std::uint8_t> bytes{};

    explicit operator bool() const { return error == ErrorCode::kNone; }
};

struct DecodeResult {
    ErrorCode error{ErrorCode::kNone};
    Frame frame{};

    explicit operator bool() const { return error == ErrorCode::kNone; }
};

std::uint32_t crc32c(const std::uint8_t* data, std::size_t size);

EncodeResult encode_frame(const Frame& frame);

DecodeResult decode_frame(const std::uint8_t* data, std::size_t size);

const char* error_message(ErrorCode error);

}  // namespace black_shore::protocol
