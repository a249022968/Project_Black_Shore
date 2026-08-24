# Project Black Shore / 黑岸计划

[English](README.md) | [简体中文](README.zh-CN.md)

> We transmit a signal not to be rescued, but to be remembered.

Project Black Shore is an open-source ESP32 desktop optical beacon and receiver. It turns the idea of a science-fiction communication device into a safe, reproducible visible-light or low-power infrared experiment. It does not implement protected-band radio transmission or RF power-amplifier control.

The current release completes P0: the Git repository scaffold, Protocol v1, Python encoding and decoding tools, a reusable C++17 protocol library, canonical test vectors, and continuous integration. Optical OOK, Manchester coding, and real GPIO input/output belong to P1. The current firmware only demonstrates protocol encoding and decoding over the serial port.

## Repository layout

```text
firmware/           Independent transmitter and receiver PlatformIO projects
protocol/           Protocol v1 specifications, C++17 library, and shared vectors
tools/              Python encoder, decoder, and future simulator entry points
tests/python/       Python unit tests and canonical-vector validation
hardware/           Transmitter, receiver, and enclosure design placeholders
docs/               Architecture, build, compliance, and product documentation
.github/workflows/  Python, C++ host, and ESP32 firmware CI
```

The byte-level protocol sources of truth are the [English specification](protocol/SPEC.md) and its [Simplified Chinese translation](protocol/SPEC.zh-CN.md). Both the Python and C++ implementations must pass the fixed vectors in [`protocol/test-vectors/v1.json`](protocol/test-vectors/v1.json).

## Quick start

Python 3.11 or later is required. The Python implementation has no third-party runtime dependencies.

```bash
python -m unittest discover -s tests/python -v

python -m tools.encoder \
  --sequence 42 \
  --unix-time-ms 1787467200123 \
  --transmitter-id 00112233445566778899aabbccddeeff \
  --project-name black-shore \
  --text "remember us"

python -m tools.decoder 425348310101000400000001000000000000000000112233445566778899aabbccddeeff010000009103651d
```

The encoder writes one hexadecimal line to standard output by default. Use `--output frame.bin` to write a binary file. The decoder accepts either a hexadecimal string or a binary file path and emits JSON. Run `python -m tools.encoder --help` and `python -m tools.decoder --help` for all options.

## C++ host tests

CMake 3.20 or later and a C++17 compiler are required:

```bash
cmake -S . -B build -DBLACK_SHORE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build --output-on-failure
```

The host test reads the canonical JSON vectors directly from the repository, so byte-level differences between the Python and C++ implementations fail CI.

## PlatformIO firmware scaffold

PlatformIO Core is required. The transmitter target is `esp32-s3-devkitc-1`; the receiver target is `esp32-c3-devkitm-1`:

```bash
pio run -d firmware/transmitter
pio run -d firmware/receiver
```

P0 does not drive external LEDs, MOSFETs, or sensors, so no external wiring is required. Connect the corresponding development board over USB and open its serial port at 115200 baud. The transmitter prints a Protocol v1 example frame, and the receiver parses an embedded canonical frame. P1 will document the real optical wiring.

## Protocol summary

All multi-byte integers use network byte order (big-endian). A frame contains a four-byte sync word, a 32-byte fixed header remainder, a versioned payload, and a four-byte CRC32C. Optional fields use TLV encoding. CRC32C covers the bytes from `version` through the end of the payload; see the protocol specification for the exact layout.

## Safety and compliance

> **Safety statement:** Project Black Shore is an experimental, educational open-source prototype, not a certified consumer product or a safety-critical system. P0 does not drive external optical hardware. Before powering any later hardware revision, independently verify its schematic, polarity, current limiting, component ratings, insulation, and thermal behavior. Never look directly into a high-intensity or infrared emitter, and do not substitute a laser unless the complete product has been designed, classified, labeled, and tested for the applicable eye-safety requirements. Operate the project only where and in ways permitted by local law. Contributors and users must not add protected-band radio transmission, RF power-amplifier control, or mechanisms that bypass electrical, optical, or regulatory safeguards.

- Do not implement or instruct unlicensed transmission at `1420.40575177 MHz` or any other protected band.
- The default physical channel is a current-limited, compliant LED. Any laser design must satisfy applicable eye-safety and product regulations.
- CRC32C only detects corruption and does not authenticate a sender. A SHA-256 hash is not a digital signature either. A future release may evaluate Ed25519 for device authentication.

See [SECURITY.md](.github/SECURITY.md) for security reporting and [CONTRIBUTING.md](.github/CONTRIBUTING.md) for the contribution workflow.

## Cosmic-contact safety statement

Project Black Shore is an educational, artistic, and local optical-communication experiment. It is not a system for initiating extraterrestrial contact, and no observation produced by it should be treated as proof of extraterrestrial intelligence without independent scientific verification.

If the device appears to receive an unexplained signal or if you encounter an unknown object, material, or entity that you believe may have an extraterrestrial origin:

1. Stop the beacon and any other active transmission. Do not reply, increase power, change frequency, or transmit your precise location on your own initiative.
2. Keep a safe distance. Do not touch, open, move, smell, taste, energize, connect, or bring an unknown object or material indoors. Avoid direct optical exposure and treat possible biological, chemical, electrical, thermal, and radiation hazards as unknown.
3. Protect people first. Leave the immediate area when there is any sign of injury, contamination, unusual heat, odor, light, sound, radiation, or electrical activity. Contact local emergency services for an immediate hazard.
4. Preserve evidence without approaching it. Record time, location, instrument settings, raw captures, checksums, photographs, and witness observations. Keep original files unchanged and distinguish direct observations from interpretation.
5. Seek independent verification through qualified observatories, universities, scientific institutions, or relevant public authorities. Do not rely on a single device, person, social-media post, or AI-generated interpretation.
6. Do not publish exact coordinates, personal information, or sensational claims before safety review and independent verification. Communicate uncertainty clearly and do not encourage others to approach the site.
7. Follow local law, emergency instructions, laboratory biosafety practice, and guidance from competent scientific and public-health authorities. Do not attempt capture, containment, transport, negotiation, or medical experimentation yourself.

These precautions apply to any unexplained event, regardless of its eventual cause. They are conservative project guidance, not a substitute for emergency, medical, public-health, planetary-protection, or legal expertise.

## Exchange and collaboration

Project Black Shore grows through sincere exchange and practical collaboration. We welcome makers, engineers, researchers, designers, science communicators, and everyone who remains curious about the universe. If you share an interest in safe optical communication, ESP32 hardware, protocol design, receiver experiments, open-source documentation, original science-fiction design, or public education about extraterrestrial civilizations, you are welcome to get in touch.

Good collaboration may begin with a small test, a careful review, a reproducible observation, or a new question. We hope to connect people from different fields, turn imagination into verifiable engineering, and explore the unknown with openness, patience, and respect for evidence.

Scan the WeChat QR code below and include **“Project Black Shore” plus a short introduction and collaboration topic** in your request so that the context is clear.

For longer proposals, technical reports, research discussions, media inquiries, or collaboration plans, email **[249022968@163.com](mailto:249022968@163.com)**. A subject such as **`[Project Black Shore] Your topic`** and a concise introduction will help the message receive the right context. Thoughtful ideas, reproducible results, and honest questions are always welcome.

![Project Black Shore WeChat contact QR code](docs/images/wechat-contact.jpg)

> Please do not send passwords, API keys, device private keys, confidential employer information, or third-party material that you are not authorized to share. This contact channel does not guarantee an immediate reply, commercial engagement, or acceptance of every proposal. Unsolicited advertising and unrelated promotion may not receive a response.

## Support the exploration

Every contribution is a vote of confidence in curiosity, open source, and careful engineering. Your support helps Project Black Shore keep its protocol, firmware, experiments, and documentation open, and gives us more time to explore the possibility of extraterrestrial civilizations through safe optical communication, reproducible experiments, and rational scientific discussion.

Thank you for helping a small signal travel a little farther. Whether or not humanity ever receives an answer from the stars, the knowledge, tools, and community we build together already make the journey worthwhile.

![Alipay support QR code](docs/images/alipay-support.jpg)

> Sponsorship is entirely voluntary. It does not constitute a purchase, change the open-source licenses, guarantee a result, or provide priority access to features or support. Please verify the recipient information in Alipay before confirming payment.

## Licenses

- Software: Apache License 2.0 — [LICENSE](LICENSE)
- Hardware designs: CERN Open Hardware Licence Version 2 - Strongly Reciprocal — [LICENSE-HARDWARE](LICENSE-HARDWARE)
- Documentation and original artwork: Creative Commons Attribution-ShareAlike 4.0 International — [LICENSE-DOCS](LICENSE-DOCS)

Third-party material retains its own license. The licenses above do not automatically grant rights to project names, trademarks, or brand identity.
