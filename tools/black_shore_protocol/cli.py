"""Command-line interfaces for Protocol v1."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .protocol import (
    MESSAGE_TYPE_BEACON,
    PROTOCOL_VERSION,
    TLV_PROJECT_NAME,
    TLV_SHORT_TEXT,
    Frame,
    Payload,
    ProtocolError,
    Tlv,
    decode_frame,
    encode_frame,
)


def _configure_stdio() -> None:
    """Use UTF-8 consistently for bilingual CLI text on every platform."""

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8")


def _integer(text: str) -> int:
    try:
        return int(text, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"invalid integer / 非法整数: {text}"
        ) from exc


def _hex_bytes(text: str, *, expected_length: int | None = None) -> bytes:
    compact = "".join(text.split()).replace("-", "")
    try:
        value = bytes.fromhex(compact)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "value must be hexadecimal bytes / 值必须是十六进制字节"
        ) from exc
    if expected_length is not None and len(value) != expected_length:
        raise argparse.ArgumentTypeError(
            f"value must contain exactly {expected_length} bytes / "
            f"值必须恰好包含 {expected_length} 字节"
        )
    return value


def _transmitter_id(text: str) -> bytes:
    return _hex_bytes(text, expected_length=16)


def _custom_tlv(text: str) -> Tlv:
    try:
        type_text, value_text = text.split(":", 1)
        tlv_type = int(type_text, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "TLV must use TYPE:HEX format / TLV 必须采用 TYPE:HEX 格式"
        ) from exc
    if not 0 <= tlv_type <= 0xFF:
        raise argparse.ArgumentTypeError(
            "TLV type must be in range 0..255 / TLV 类型必须在 0..255 范围内"
        )
    return Tlv(tlv_type, _hex_bytes(value_text))


def _encode_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Encode a Protocol v1 frame / 编码 Protocol v1 帧"
    )
    parser.add_argument(
        "--message-type",
        type=_integer,
        default=MESSAGE_TYPE_BEACON,
        help="message type integer / 消息类型整数",
    )
    parser.add_argument(
        "--sequence", type=_integer, default=0, help="sequence number / 序列号"
    )
    parser.add_argument(
        "--unix-time-ms",
        type=_integer,
        default=0,
        help="Unix time in milliseconds; 0 means unknown / Unix 毫秒时间；0 表示未知",
    )
    parser.add_argument(
        "--transmitter-id",
        type=_transmitter_id,
        required=True,
        help="16-byte hexadecimal transmitter ID / 16 字节十六进制发送端 ID",
    )
    parser.add_argument(
        "--reference-frame",
        type=_integer,
        default=0,
        help="reference-frame integer / 参考系整数",
    )
    parser.add_argument(
        "--coordinate-format",
        type=_integer,
        default=0,
        help="coordinate-format integer / 坐标格式整数",
    )
    parser.add_argument(
        "--project-name", help="append a UTF-8 project-name TLV / 添加 UTF-8 项目名称 TLV"
    )
    parser.add_argument(
        "--text", help="append a UTF-8 short-text TLV / 添加 UTF-8 短文本 TLV"
    )
    parser.add_argument(
        "--tlv",
        action="append",
        type=_custom_tlv,
        default=[],
        metavar="TYPE:HEX",
        help="append an arbitrary TLV; repeatable / 添加任意 TLV；可重复",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write binary output to this file / 将二进制输出写入此文件",
    )
    return parser


def encode_main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = _encode_parser()
    args = parser.parse_args(argv)
    tlvs: list[Tlv] = []
    if args.project_name is not None:
        tlvs.append(Tlv(TLV_PROJECT_NAME, args.project_name.encode("utf-8")))
    if args.text is not None:
        tlvs.append(Tlv(TLV_SHORT_TEXT, args.text.encode("utf-8")))
    tlvs.extend(args.tlv)

    try:
        encoded = encode_frame(
            Frame(
                version=PROTOCOL_VERSION,
                message_type=args.message_type,
                sequence=args.sequence,
                unix_time_ms=args.unix_time_ms,
                transmitter_id=args.transmitter_id,
                payload=Payload(
                    reference_frame=args.reference_frame,
                    coordinate_format=args.coordinate_format,
                    tlvs=tuple(tlvs),
                ),
            )
        )
    except ProtocolError as exc:
        parser.error(str(exc))

    if args.output is not None:
        args.output.write_bytes(encoded)
    else:
        print(encoded.hex())
    return 0


def _decode_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Decode a Protocol v1 frame / 解码 Protocol v1 帧"
    )
    parser.add_argument(
        "input",
        help="continuous hexadecimal frame or binary file path / 连续十六进制帧或二进制文件路径",
    )
    parser.add_argument(
        "--input-format",
        choices=("auto", "hex", "binary"),
        default="auto",
        help="input format; auto detects an existing file / 输入格式；auto 会识别现有文件",
    )
    return parser


def _read_input(value: str, input_format: str) -> bytes:
    path = Path(value)
    if input_format == "binary" or (input_format == "auto" and path.is_file()):
        return path.read_bytes()
    return _hex_bytes(value)


def _text_or_none(value: bytes) -> str | None:
    try:
        return value.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _frame_document(frame: Frame) -> dict[str, object]:
    tlvs = []
    for tlv in frame.payload.tlvs:
        item: dict[str, object] = {"type": tlv.type, "value_hex": tlv.value.hex()}
        if tlv.type in (TLV_PROJECT_NAME, TLV_SHORT_TEXT):
            item["text"] = _text_or_none(tlv.value)
        tlvs.append(item)
    return {
        "version": frame.version,
        "message_type": frame.message_type,
        "sequence": frame.sequence,
        "unix_time_ms": frame.unix_time_ms,
        "transmitter_id": frame.transmitter_id.hex(),
        "payload": {
            "version": frame.payload.version,
            "reference_frame": frame.payload.reference_frame,
            "coordinate_format": frame.payload.coordinate_format,
            "tlvs": tlvs,
        },
    }


def decode_main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = _decode_parser()
    args = parser.parse_args(argv)
    try:
        raw = _read_input(args.input, args.input_format)
        frame = decode_frame(raw)
    except (OSError, ProtocolError, argparse.ArgumentTypeError) as exc:
        print(f"error / 错误: {exc}", file=sys.stderr)
        return 2
    # ASCII 转义让重定向/管道在 Windows 代码页与 UTF-8 CI 中保持一致；
    # JSON 使用者解析后仍会得到原始 Unicode 文本。
    print(json.dumps(_frame_document(frame), ensure_ascii=True, indent=2))
    return 0
