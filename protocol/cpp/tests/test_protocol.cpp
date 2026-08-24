#include "black_shore/protocol.hpp"

#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <regex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace protocol = black_shore::protocol;

namespace {

int failure_count = 0;

void check(bool condition, const std::string& message) {
    if (!condition) {
        std::cerr << "FAIL: " << message << '\n';
        ++failure_count;
    }
}

std::vector<std::uint8_t> from_hex(const std::string& text) {
    if ((text.size() % 2U) != 0U) {
        throw std::runtime_error("odd-length hexadecimal input");
    }
    std::vector<std::uint8_t> output;
    output.reserve(text.size() / 2U);
    for (std::size_t offset = 0; offset < text.size(); offset += 2U) {
        output.push_back(static_cast<std::uint8_t>(
            std::stoul(text.substr(offset, 2U), nullptr, 16)));
    }
    return output;
}

std::vector<std::string> load_frame_hex_values(const std::string& repository_root) {
    const std::string path =
        repository_root + "/protocol/test-vectors/v1.json";
    std::ifstream input(path, std::ios::binary);
    if (!input) {
        throw std::runtime_error("cannot open canonical vector file: " + path);
    }
    std::ostringstream buffer;
    buffer << input.rdbuf();
    const std::string document = buffer.str();

    const std::regex pattern(R"json("frame_hex"\s*:\s*"([0-9a-f]+)")json");
    std::vector<std::string> values;
    for (std::sregex_iterator it(document.begin(), document.end(), pattern), end;
         it != end;
         ++it) {
        values.push_back((*it)[1].str());
    }
    if (values.size() != 2U) {
        throw std::runtime_error("expected exactly two canonical v1 vectors");
    }
    return values;
}

protocol::Frame make_minimal_frame() {
    protocol::Frame frame;
    frame.message_type = protocol::kMessageTypeBeacon;
    frame.sequence = 1;
    frame.unix_time_ms = 0;
    frame.transmitter_id = {
        0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77,
        0x88, 0x99, 0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF,
    };
    return frame;
}

protocol::Frame make_tlv_frame() {
    protocol::Frame frame;
    frame.message_type = protocol::kMessageTypeBeacon;
    frame.sequence = 42;
    frame.unix_time_ms = 1787467200123ULL;
    frame.transmitter_id = {
        0xFF, 0xEE, 0xDD, 0xCC, 0xBB, 0xAA, 0x99, 0x88,
        0x77, 0x66, 0x55, 0x44, 0x33, 0x22, 0x11, 0x00,
    };
    frame.payload.reference_frame =
        protocol::kReferenceFrameSolarSystemBarycentric;
    frame.payload.tlvs = {
        {protocol::kTlvProjectName,
         {'b', 'l', 'a', 'c', 'k', '-', 's', 'h', 'o', 'r', 'e'}},
        {protocol::kTlvShortText,
         {0xE8, 0xAE, 0xB0, 0xE4, 0xBD, 0x8F,
          0xE6, 0x88, 0x91, 0xE4, 0xBB, 0xAC}},
        {0x80, {0xDE, 0xAD, 0xBE, 0xEF}},
    };
    return frame;
}

void test_crc32c() {
    const std::array<std::uint8_t, 9> check_input{
        {'1', '2', '3', '4', '5', '6', '7', '8', '9'}};
    check(
        protocol::crc32c(check_input.data(), check_input.size()) == 0xE3069283U,
        "CRC32C standard check value");
    check(protocol::crc32c(nullptr, 0) == 0U, "CRC32C empty input");
}

void test_canonical_vectors(const std::vector<std::string>& frame_hex_values) {
    const std::array<protocol::Frame, 2> frames{
        make_minimal_frame(), make_tlv_frame()};
    for (std::size_t index = 0; index < frames.size(); ++index) {
        const protocol::EncodeResult encoded = protocol::encode_frame(frames[index]);
        check(static_cast<bool>(encoded), "canonical vector encodes");
        check(
            encoded.bytes == from_hex(frame_hex_values[index]),
            "C++ bytes match canonical JSON vector " + std::to_string(index));

        const protocol::DecodeResult decoded =
            protocol::decode_frame(encoded.bytes.data(), encoded.bytes.size());
        check(static_cast<bool>(decoded), "canonical vector decodes");
        check(decoded.frame == frames[index], "decoded frame equals input frame");
    }
}

void test_validation(const std::string& minimal_hex) {
    std::vector<std::uint8_t> bytes = from_hex(minimal_hex);
    bytes[36] ^= 1U;
    const protocol::DecodeResult bad_crc =
        protocol::decode_frame(bytes.data(), bytes.size());
    check(
        bad_crc.error == protocol::ErrorCode::kCrcMismatch,
        "payload corruption is rejected by CRC32C");

    bytes = from_hex(minimal_hex);
    const protocol::DecodeResult trailing =
        protocol::decode_frame(bytes.data(), bytes.size() - 1U);
    check(
        trailing.error == protocol::ErrorCode::kLengthMismatch,
        "truncated frame is rejected by length");

    bytes = from_hex(minimal_hex);
    bytes[0] ^= 0xFFU;
    const protocol::DecodeResult bad_sync =
        protocol::decode_frame(bytes.data(), bytes.size());
    check(
        bad_sync.error == protocol::ErrorCode::kInvalidSync,
        "invalid sync is rejected");
}

}  // namespace

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "usage: black_shore_protocol_tests REPOSITORY_ROOT\n";
        return 2;
    }
    try {
        const std::vector<std::string> frame_hex_values =
            load_frame_hex_values(argv[1]);
        test_crc32c();
        test_canonical_vectors(frame_hex_values);
        test_validation(frame_hex_values[0]);
    } catch (const std::exception& error) {
        std::cerr << "test setup failed: " << error.what() << '\n';
        return 2;
    }

    if (failure_count != 0) {
        std::cerr << failure_count << " C++ protocol test(s) failed\n";
        return 1;
    }
    std::cout << "All C++ protocol tests passed\n";
    return 0;
}
