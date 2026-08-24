"""Byte-accurate Project Black Shore Protocol v1 implementation."""

from __future__ import annotations

from dataclasses import dataclass
import struct

SYNC_WORD = b"BSH1"
PROTOCOL_VERSION = 1
PAYLOAD_VERSION = 1

MESSAGE_TYPE_BEACON = 0x01
MESSAGE_TYPE_STATUS = 0x02

REFERENCE_FRAME_UNSPECIFIED = 0x00
REFERENCE_FRAME_SOLAR_SYSTEM_BARYCENTRIC = 0x01
COORDINATE_FORMAT_NONE = 0x00

TLV_PROJECT_NAME = 0x01
TLV_SHORT_TEXT = 0x02
TLV_COORDINATE_DATA = 0x10
TLV_REFERENCE_DATA = 0x11

HEADER_SIZE = 36
CRC_SIZE = 4
MINIMUM_PAYLOAD_SIZE = 4
MINIMUM_FRAME_SIZE = HEADER_SIZE + MINIMUM_PAYLOAD_SIZE + CRC_SIZE
MAX_PAYLOAD_SIZE = 0xFFFF

_HEADER_FORMAT = ">4sBBHIQ16s"
_HEADER_STRUCT = struct.Struct(_HEADER_FORMAT)
_TLV_HEADER_STRUCT = struct.Struct(">BH")


class ProtocolError(ValueError):
    """Raised when a frame cannot be represented or is invalid."""


@dataclass(frozen=True, slots=True)
class Tlv:
    type: int
    value: bytes


@dataclass(frozen=True, slots=True)
class Payload:
    version: int = PAYLOAD_VERSION
    reference_frame: int = REFERENCE_FRAME_UNSPECIFIED
    coordinate_format: int = COORDINATE_FORMAT_NONE
    tlvs: tuple[Tlv, ...] = ()


@dataclass(frozen=True, slots=True)
class Frame:
    message_type: int
    sequence: int
    unix_time_ms: int
    transmitter_id: bytes
    payload: Payload
    version: int = PROTOCOL_VERSION


def _require_uint(name: str, value: int, bits: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ProtocolError(f"{name} must be an integer")
    maximum = (1 << bits) - 1
    if not 0 <= value <= maximum:
        raise ProtocolError(f"{name} must be in range 0..{maximum}")


def crc32c(data: bytes | bytearray | memoryview) -> int:
    """Return CRC-32C/Castagnoli using the parameters in protocol/SPEC.md."""

    crc = 0xFFFFFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            mask = -(crc & 1) & 0xFFFFFFFF
            crc = (crc >> 1) ^ (0x82F63B78 & mask)
    return crc ^ 0xFFFFFFFF


def encode_payload(payload: Payload) -> bytes:
    _require_uint("payload.version", payload.version, 8)
    _require_uint("payload.reference_frame", payload.reference_frame, 8)
    _require_uint("payload.coordinate_format", payload.coordinate_format, 8)
    if payload.version != PAYLOAD_VERSION:
        raise ProtocolError(f"unsupported payload version: {payload.version}")

    encoded = bytearray(
        (payload.version, payload.reference_frame, payload.coordinate_format, 0)
    )
    for index, tlv in enumerate(payload.tlvs):
        _require_uint(f"payload.tlvs[{index}].type", tlv.type, 8)
        if not isinstance(tlv.value, bytes):
            raise ProtocolError(f"payload.tlvs[{index}].value must be bytes")
        if len(tlv.value) > 0xFFFF:
            raise ProtocolError(f"payload.tlvs[{index}].value is too long")
        encoded.extend(_TLV_HEADER_STRUCT.pack(tlv.type, len(tlv.value)))
        encoded.extend(tlv.value)

    if len(encoded) > MAX_PAYLOAD_SIZE:
        raise ProtocolError("payload exceeds the uint16 payload_length limit")
    return bytes(encoded)


def decode_payload(data: bytes) -> Payload:
    if len(data) < MINIMUM_PAYLOAD_SIZE:
        raise ProtocolError("payload is shorter than the 4-byte v1 envelope")

    version, reference_frame, coordinate_format, reserved = data[:4]
    if version != PAYLOAD_VERSION:
        raise ProtocolError(f"unsupported payload version: {version}")
    if reserved != 0:
        raise ProtocolError("payload reserved byte must be zero")

    tlvs: list[Tlv] = []
    offset = MINIMUM_PAYLOAD_SIZE
    while offset < len(data):
        if len(data) - offset < _TLV_HEADER_STRUCT.size:
            raise ProtocolError("truncated TLV header")
        tlv_type, value_length = _TLV_HEADER_STRUCT.unpack_from(data, offset)
        offset += _TLV_HEADER_STRUCT.size
        value_end = offset + value_length
        if value_end > len(data):
            raise ProtocolError("truncated TLV value")
        tlvs.append(Tlv(tlv_type, data[offset:value_end]))
        offset = value_end

    return Payload(version, reference_frame, coordinate_format, tuple(tlvs))


def encode_frame(frame: Frame) -> bytes:
    _require_uint("frame.version", frame.version, 8)
    _require_uint("frame.message_type", frame.message_type, 8)
    _require_uint("frame.sequence", frame.sequence, 32)
    _require_uint("frame.unix_time_ms", frame.unix_time_ms, 64)
    if frame.version != PROTOCOL_VERSION:
        raise ProtocolError(f"unsupported protocol version: {frame.version}")
    if not isinstance(frame.transmitter_id, bytes) or len(frame.transmitter_id) != 16:
        raise ProtocolError("transmitter_id must contain exactly 16 bytes")

    payload = encode_payload(frame.payload)
    header = _HEADER_STRUCT.pack(
        SYNC_WORD,
        frame.version,
        frame.message_type,
        len(payload),
        frame.sequence,
        frame.unix_time_ms,
        frame.transmitter_id,
    )
    checksum = crc32c(header[len(SYNC_WORD) :] + payload)
    return header + payload + struct.pack(">I", checksum)


def decode_frame(data: bytes) -> Frame:
    if not isinstance(data, bytes):
        raise ProtocolError("frame input must be bytes")
    if len(data) < HEADER_SIZE + CRC_SIZE:
        raise ProtocolError("frame is shorter than the fixed header and CRC")

    (
        sync_word,
        version,
        message_type,
        payload_length,
        sequence,
        unix_time_ms,
        transmitter_id,
    ) = _HEADER_STRUCT.unpack_from(data)

    if sync_word != SYNC_WORD:
        raise ProtocolError("invalid sync word")
    if version != PROTOCOL_VERSION:
        raise ProtocolError(f"unsupported protocol version: {version}")

    expected_length = HEADER_SIZE + payload_length + CRC_SIZE
    if len(data) != expected_length:
        raise ProtocolError(
            f"frame length mismatch: expected {expected_length}, got {len(data)}"
        )
    if payload_length < MINIMUM_PAYLOAD_SIZE:
        raise ProtocolError("payload_length is shorter than the v1 envelope")

    payload_end = HEADER_SIZE + payload_length
    stored_checksum = struct.unpack_from(">I", data, payload_end)[0]
    computed_checksum = crc32c(data[len(SYNC_WORD) : payload_end])
    if stored_checksum != computed_checksum:
        raise ProtocolError(
            f"CRC32C mismatch: stored {stored_checksum:08x}, "
            f"computed {computed_checksum:08x}"
        )

    payload = decode_payload(data[HEADER_SIZE:payload_end])
    return Frame(
        message_type=message_type,
        sequence=sequence,
        unix_time_ms=unix_time_ms,
        transmitter_id=transmitter_id,
        payload=payload,
        version=version,
    )
