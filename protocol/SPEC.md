# Project Black Shore Protocol v1

[English](SPEC.md) | [简体中文](SPEC.zh-CN.md)

Status: Stable for P0 interoperability
Protocol version: `1`
Byte order: network byte order (big-endian) for every multi-byte integer

## 1. Design goals and scope

Protocol v1 is a compact, deterministic envelope for a low-rate optical link. It carries device identity, sequence, time, an explicitly versioned reference/coordinate payload, and optional TLV data. It does not define OOK, Manchester coding, symbol timing, optical power, or hardware wiring; those are physical-layer concerns for P1.

CRC32C detects accidental corruption only. It does not authenticate a sender. SHA-256 alone is also not a digital signature; future authenticity support must use a separately specified signature scheme such as Ed25519.

## 2. Complete frame

```text
0                   1                   2                   3
0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-------------------------------+
|            sync_word          |  4 bytes
+-------+-------+---------------+
|version|msgtype| payload_length|  4 bytes
+-------------------------------+
|            sequence           |  4 bytes
+-------------------------------+
|          unix_time_ms         |  8 bytes
|                               |
+-------------------------------+
|        transmitter_id         | 16 bytes
|                               |
|                               |
|                               |
+-------------------------------+
|       payload (variable)      | payload_length bytes
+-------------------------------+
|             crc32c            |  4 bytes
+-------------------------------+
```

The total frame length is `40 + payload_length` bytes. A valid v1 payload is at least 4 bytes, so the minimum valid frame is 44 bytes. The maximum representable payload is 65,535 bytes and maximum frame is 65,575 bytes.

| Offset | Size | Type | Field | v1 rule |
|---:|---:|---|---|---|
| 0 | 4 | bytes | `sync_word` | Exactly `42 53 48 31` (ASCII `BSH1`) |
| 4 | 1 | `uint8` | `version` | Exactly `0x01` |
| 5 | 1 | `uint8` | `message_type` | See section 3 |
| 6 | 2 | `uint16` | `payload_length` | Number of payload bytes only |
| 8 | 4 | `uint32` | `sequence` | Sender-controlled wrapping sequence counter |
| 12 | 8 | `uint64` | `unix_time_ms` | Milliseconds since Unix epoch; `0` means unknown |
| 20 | 16 | bytes | `transmitter_id` | Opaque stable 128-bit identifier; UUID byte order when represented as UUID |
| 36 | N | bytes | `payload` | Versioned payload defined in section 4 |
| 36+N | 4 | `uint32` | `crc32c` | CRC32C encoded big-endian |

Receivers must use `payload_length` to determine the exact frame boundary. A standalone decoder must reject trailing or missing bytes. A streaming sync finder may retain trailing bytes as the start of the next frame.

## 3. Message types

| Value | Name | Meaning |
|---:|---|---|
| `0x01` | `BEACON` | Periodic identity/reference beacon |
| `0x02` | `STATUS` | Device status; payload envelope remains unchanged |
| `0x03`–`0x7F` | Reserved | Reserved for future standard messages |
| `0x80`–`0xFF` | Experimental | Local experiments; not guaranteed interoperable |

Implementations must preserve unknown `message_type` values when decoding. An application may decide not to process them.

## 4. Payload envelope v1

The payload always starts with the following four bytes, followed by zero or more TLVs:

| Payload offset | Size | Type | Field | v1 rule |
|---:|---:|---|---|---|
| 0 | 1 | `uint8` | `payload_version` | Exactly `0x01` |
| 1 | 1 | `uint8` | `reference_frame` | See section 4.1 |
| 2 | 1 | `uint8` | `coordinate_format` | See section 4.2 |
| 3 | 1 | `uint8` | `reserved` | Must be zero; reject otherwise |
| 4 | variable | TLVs | `optional_fields` | Zero or more complete TLVs |

This four-byte envelope is the Protocol v1 coordinate/reference placeholder. Its own version allows the payload semantics to evolve independently of the outer frame. `reference_frame = 0` and `coordinate_format = 0` form a valid payload when no coordinate information is available.

### 4.1 Reference frame

| Value | Name |
|---:|---|
| `0x00` | `UNSPECIFIED` |
| `0x01` | `SOLAR_SYSTEM_BARYCENTRIC` |
| `0x02`–`0x7F` | Reserved |
| `0x80`–`0xFF` | Experimental |

### 4.2 Coordinate format

| Value | Name | Rule |
|---:|---|---|
| `0x00` | `NONE` | No coordinate TLV is asserted |
| `0x01`–`0x7F` | Reserved | A future specification must define units, axes, epoch and binary encoding |
| `0x80`–`0xFF` | Experimental | Locally defined; not guaranteed interoperable |

Protocol v1 deliberately does not assign a standard coordinate numeric format. This prevents apparently precise but ambiguous coordinates from being emitted before units, epoch, origin, axes, uncertainty, and canonical pulsar selection are specified.

## 5. TLV fields

Each TLV has a 3-byte header followed by its value:

```text
+--------+----------------+-------------------+
| type   | value_length   | value             |
| uint8  | uint16, BE     | value_length bytes|
+--------+----------------+-------------------+
```

TLVs are ordered and may repeat. A decoder must preserve unknown types and their raw values. A truncated TLV header or value invalidates the complete frame.

| Type | Name | Value |
|---:|---|---|
| `0x01` | `PROJECT_NAME` | UTF-8 bytes, recommended lowercase ASCII, 1–64 bytes |
| `0x02` | `SHORT_TEXT` | UTF-8 bytes, 0–280 bytes |
| `0x10` | `COORDINATE_DATA` | Opaque coordinate bytes; only meaningful when `coordinate_format != 0` |
| `0x11` | `REFERENCE_DATA` | Opaque supporting reference data versioned by the payload context |
| `0x12`–`0x7F` | Reserved | Future standard TLVs |
| `0x80`–`0xFF` | Experimental | Local experiments |

The protocol parser validates framing and lengths, not UTF-8 semantics. Human-facing applications should decode text strictly and report invalid text without discarding the raw TLV bytes.

## 6. CRC32C

The checksum is CRC-32C (Castagnoli):

- normal polynomial: `0x1EDC6F41`
- reflected polynomial used by the reference implementations: `0x82F63B78`
- initial value: `0xFFFFFFFF`
- input and output reflected
- final XOR: `0xFFFFFFFF`
- check value for ASCII `123456789`: `0xE3069283`

CRC input begins at frame offset 4 (`version`) and ends at the last payload byte. The 4-byte sync word and the stored CRC field are not included. The computed 32-bit value is appended in big-endian order.

## 7. Validation order

A standalone decoder must, at minimum:

1. reject buffers shorter than 40 bytes;
2. verify the sync word;
3. verify outer protocol version 1;
4. read `payload_length` and require exact total length `40 + payload_length`;
5. require a payload of at least 4 bytes;
6. verify CRC32C before exposing decoded content;
7. verify payload version 1 and reserved byte zero;
8. parse every TLV exactly to the payload boundary.

Integer overflow must be avoided when calculating lengths. Implementations may impose a lower application-specific maximum payload before allocating memory, but must document it.

## 8. Canonical examples

Canonical machine-readable vectors are stored in `test-vectors/v1.json`; the matching continuous hexadecimal representation is stored in `test-vectors/*.hex`. Whitespace in `.hex` files is not part of the frame. Tests must treat the JSON `frame_hex` value as fixed expected output, not regenerate it before comparison.

The minimal vector has:

- message type `BEACON`
- sequence `1`
- unknown time (`0`)
- transmitter ID `00112233445566778899aabbccddeeff`
- payload envelope `01 00 00 00`
- no TLVs

The TLV vector demonstrates project name and UTF-8 short text while retaining `coordinate_format = NONE`.

## 9. Versioning

Changing field offsets, integer byte order, CRC coverage, or meanings assigned to existing values requires a new outer protocol version. Extending reserved message/TLV values can remain within v1 if old decoders can safely preserve or skip them. Changing the four-byte payload envelope requires a new `payload_version` and a separately documented parser.
