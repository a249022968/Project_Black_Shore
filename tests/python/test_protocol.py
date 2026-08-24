from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

from tools.black_shore_protocol import (
    Frame,
    Payload,
    ProtocolError,
    Tlv,
    crc32c,
    decode_frame,
    encode_frame,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
VECTOR_PATH = REPOSITORY_ROOT / "protocol" / "test-vectors" / "v1.json"


def load_vectors() -> dict[str, object]:
    return json.loads(VECTOR_PATH.read_text(encoding="utf-8"))


def frame_from_document(document: dict[str, object]) -> Frame:
    payload_document = document["payload"]
    assert isinstance(payload_document, dict)
    tlv_documents = payload_document["tlvs"]
    assert isinstance(tlv_documents, list)
    tlvs = tuple(
        Tlv(int(tlv["type"]), bytes.fromhex(str(tlv["value_hex"])))
        for tlv in tlv_documents
    )
    return Frame(
        version=int(document["version"]),
        message_type=int(document["message_type"]),
        sequence=int(document["sequence"]),
        unix_time_ms=int(document["unix_time_ms"]),
        transmitter_id=bytes.fromhex(str(document["transmitter_id_hex"])),
        payload=Payload(
            version=int(payload_document["version"]),
            reference_frame=int(payload_document["reference_frame"]),
            coordinate_format=int(payload_document["coordinate_format"]),
            tlvs=tlvs,
        ),
    )


class Crc32cTests(unittest.TestCase):
    def test_standard_check_value(self) -> None:
        self.assertEqual(crc32c(b"123456789"), 0xE3069283)

    def test_empty_input(self) -> None:
        self.assertEqual(crc32c(b""), 0)


class CanonicalVectorTests(unittest.TestCase):
    def test_encoder_matches_every_fixed_vector(self) -> None:
        vector_set = load_vectors()
        for vector in vector_set["vectors"]:
            with self.subTest(vector=vector["name"]):
                frame = frame_from_document(vector["frame"])
                encoded = encode_frame(frame)
                self.assertEqual(encoded.hex(), vector["frame_hex"])
                self.assertEqual(
                    encoded[-4:].hex(),
                    vector["crc32c_hex"],
                )

    def test_decoder_matches_every_fixed_vector(self) -> None:
        vector_set = load_vectors()
        for vector in vector_set["vectors"]:
            with self.subTest(vector=vector["name"]):
                expected = frame_from_document(vector["frame"])
                decoded = decode_frame(bytes.fromhex(vector["frame_hex"]))
                self.assertEqual(decoded, expected)

    def test_hex_copies_match_json(self) -> None:
        vector_set = load_vectors()
        for vector in vector_set["vectors"]:
            with self.subTest(vector=vector["name"]):
                hex_path = VECTOR_PATH.parent / f"{vector['name']}.hex"
                compact_hex = "".join(hex_path.read_text(encoding="ascii").split())
                self.assertEqual(compact_hex, vector["frame_hex"])


class DecoderValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        vector = load_vectors()["vectors"][0]
        self.valid_frame = bytes.fromhex(vector["frame_hex"])

    def test_rejects_corrupted_payload(self) -> None:
        corrupted = bytearray(self.valid_frame)
        corrupted[36] ^= 0x01
        with self.assertRaisesRegex(ProtocolError, "CRC32C mismatch"):
            decode_frame(bytes(corrupted))

    def test_rejects_bad_sync(self) -> None:
        corrupted = bytearray(self.valid_frame)
        corrupted[0] ^= 0xFF
        with self.assertRaisesRegex(ProtocolError, "sync word"):
            decode_frame(bytes(corrupted))

    def test_rejects_trailing_bytes(self) -> None:
        with self.assertRaisesRegex(ProtocolError, "length mismatch"):
            decode_frame(self.valid_frame + b"\x00")

    def test_rejects_truncated_tlv(self) -> None:
        frame = Frame(
            message_type=1,
            sequence=7,
            unix_time_ms=0,
            transmitter_id=bytes(16),
            payload=Payload(tlvs=(Tlv(1, b"x"),)),
        )
        encoded = bytearray(encode_frame(frame))
        encoded[42] = 2
        checksum = crc32c(encoded[4:-4])
        encoded[-4:] = checksum.to_bytes(4, "big")
        with self.assertRaisesRegex(ProtocolError, "truncated TLV value"):
            decode_frame(bytes(encoded))


class CliTests(unittest.TestCase):
    def test_encoder_cli_emits_minimal_vector(self) -> None:
        expected = load_vectors()["vectors"][0]["frame_hex"]
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "tools.encoder",
                "--sequence",
                "1",
                "--transmitter-id",
                "00112233445566778899aabbccddeeff",
            ],
            cwd=REPOSITORY_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.stdout.strip(), expected)

    def test_decoder_cli_reports_expected_fields(self) -> None:
        encoded = load_vectors()["vectors"][1]["frame_hex"]
        result = subprocess.run(
            [sys.executable, "-m", "tools.decoder", encoded],
            cwd=REPOSITORY_ROOT,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        document = json.loads(result.stdout)
        self.assertEqual(document["sequence"], 42)
        self.assertEqual(document["payload"]["tlvs"][1]["text"], "记住我们")
        self.assertEqual(document["payload"]["tlvs"][2]["value_hex"], "deadbeef")


if __name__ == "__main__":
    unittest.main()
