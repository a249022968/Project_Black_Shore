# Project Black Shore / 黑岸计划 — Codex Project Context

[English](PROJECT_CONTEXT.md) | [简体中文](PROJECT_CONTEXT.zh-CN.md)

Version: v0.1.0-draft
Date: 2026-08-23
Language: Chinese-first, English names for code identifiers

## 1. Project Summary

Project Black Shore (黑岸) is an open-source desktop sci-fi communication beacon / collectible device based on ESP32.

Core idea:
> 我们发出信号，不是为了被拯救，而是为了被记住。

The initial inspiration was a home interstellar beacon, but the production/open-source implementation MUST avoid illegal or unsafe RF transmission. The recommended v1 product direction is:

- ESP32-S3 based desktop beacon
- visible-light signaling instead of unlicensed high-power RF
- LED / eye-safe optical transmitter preferred
- optional photodiode receiver for local loopback decoding
- GNSS or NTP time source
- encoded pulsar-map / coordinate / identity / timestamp message
- open hardware + open firmware + decoder tools
- commercial kits and finished collector editions can be sold
- GitHub serves as source-of-truth; Xiaohongshu, Xianyu, Bilibili are traffic/content channels

## 2. Non-negotiable Safety / Compliance Boundary

DO NOT implement or instruct unlicensed transmission at 1420.40575177 MHz or any other protected/restricted radio astronomy band.

The original draft proposed ESP32 + Si5351 + RF power amplifier + 1420 MHz hydrogen-line transmission. This should be treated as a historical design concept only, NOT an implementation target.

For v1:
- default physical signaling: high-brightness LED / low-power optical channel
- optional laser only if eye-safe, legally marketable, and compliant with applicable laser product class requirements
- no firmware feature should enable illegal RF output
- Si5351, if retained, may only be used for lab/clock/reference experiments with no RF power stage and no protected-band transmission path

## 3. Product Positioning

This is simultaneously:
1. an open-source maker project;
2. a desk collectible / sci-fi art object;
3. an educational encoding/decoding experiment;
4. a sellable hardware product.

Target audience:
- sci-fi / Three-Body-style cosmic civilization fans
- ESP32 / electronics makers
- open-source hardware enthusiasts
- desk setup / ambient-light / cyberpunk gadget users

Avoid relying on licensed IP names, exact props, logos, quotes, or copyrighted visual designs from 《三体》 or other media. “黑岸 / Project Black Shore” should develop its own visual identity.

## 4. Proposed v1 Hardware Architecture

### Transmitter
- ESP32-S3 module, preferably ESP32-S3-WROOM-1
- USB-C power + programming
- addressable RGB LEDs for ambient status
- dedicated optical emitter: high-brightness red LED or IR LED, depending on product UX
- MOSFET driver for optical modulation
- GNSS module optional (BN-880-class or newer), or Wi-Fi NTP fallback
- OLED / small LCD optional
- rotary encoder / button optional
- buzzer optional
- safe current limiting and thermal design

### Receiver
- ESP32-S3 or ESP32-C3
- photodiode + transimpedance amplifier OR light sensor module for prototype
- comparator / ADC path
- local decoder
- USB serial output and optional browser UI

### Mechanical
- custom non-infringing sci-fi desktop enclosure
- 3D-printable STL / STEP
- transparent optical window
- internal serviceable modular design

## 5. Software Architecture

Firmware framework:
- PlatformIO
- Arduino core for ESP32 initially
- C++17

Modules:
- app_state
- beacon_protocol
- frame_encoder
- optical_tx
- time_source
- identity
- storage
- display
- diagnostics

Receiver modules:
- optical_rx
- clock_recovery
- frame_decoder
- crc
- payload_parser
- ui/debug output

Host tools:
- Python 3.11+
- protocol encoder/decoder
- frame simulator
- sample signal generator
- validation CLI

## 6. Protocol Direction

Original draft frame:
[preamble][prime signature][367x367 pulsar bitmap][SHA256 timestamp][CRC32]

Problems:
- 367x367 = 134,689 bits, very large for a slow optical link
- SHA256("367" + UTC timestamp) is not a signature; anyone can recompute it
- a bitmap is visually evocative but difficult to interpret without shared projection assumptions
- '30 strongest pulsars' is not a stable universal selection rule

Recommended v1 frame should be compact, self-describing, versioned, and decodable by humans/software.

Suggested frame:
- sync word
- protocol version
- frame length
- message type
- project identifier
- transmitter instance ID
- time encoding
- Earth/Solar-System reference payload
- selected pulsar records using normalized quantities
- optional human-readable short text bytes
- integrity CRC32C
- optional Ed25519 digital signature for authenticating a specific device/project key

SHA256 may be used as a content hash but not described as a cryptographic signature.

## 7. Repository Target Structure

black-shore/
├── .github/
│   ├── workflows/
│   │   ├── firmware-ci.yml
│   │   ├── python-ci.yml
│   │   └── release.yml
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── CODE_OF_CONDUCT.md
│   ├── CONTRIBUTING.md
│   ├── SECURITY.md
│   └── SUPPORT.md
├── firmware/
│   ├── transmitter/
│   │   ├── platformio.ini
│   │   ├── src/
│   │   ├── include/
│   │   └── test/
│   └── receiver/
│       ├── platformio.ini
│       ├── src/
│       ├── include/
│       └── test/
├── hardware/
│   ├── transmitter/
│   │   ├── kicad/
│   │   ├── bom/
│   │   └── manufacturing/
│   ├── receiver/
│   └── enclosure/
├── protocol/
│   ├── SPEC.md
│   ├── SPEC.zh-CN.md
│   ├── schema/
│   └── test-vectors/
├── tools/
│   ├── encoder/
│   ├── decoder/
│   └── simulator/
├── docs/
│   ├── architecture/
│   ├── build-guides/
│   ├── compliance/
│   ├── product/
│   └── images/
├── examples/
├── data/
├── LICENSE
├── LICENSE-HARDWARE
├── LICENSE-DOCS
├── README.md
├── README.zh-CN.md
├── CHANGELOG.md
├── CITATION.cff
└── FUNDING.yml

## 8. Licensing Recommendation

Use separate licenses by artifact type:
- software: MIT or Apache-2.0
- hardware design: CERN-OHL-S-2.0 or CERN-OHL-P-2.0
- documentation/artwork: CC BY-SA 4.0, unless commercial artwork should remain proprietary

Codex should NOT blindly put all assets under MIT.

## 9. Commercialization

Possible SKUs:
- Open Source Edition: documentation + firmware + 3D-print files
- DIY Kit: PCB + components + enclosure parts
- Finished Collector Edition: assembled/calibrated/tested device

Optional future add-ons:
- receiver module
- acrylic display stand
- premium metal enclosure
- serialized device certificate

## 10. Monetization / Support

Desired support channels:
- Alipay support / sponsor entry
- WeChat support / sponsor entry
- GitHub FUNDING.yml for supported external funding links

Do not hard-code private payment credentials or personal secrets in the repository.
If static QR images are used, they should be stored only after verifying privacy and platform compliance.

## 11. Distribution / Growth Channels

GitHub:
- source of truth
- releases
- issues/discussions
- build docs

Bilibili:
- build logs
- protocol explanation
- demo videos
- link users back to GitHub / compliant shop channel

Xiaohongshu:
- product photography
- desk setup / maker story / build progress
- avoid prohibited off-platform diversion behavior

Xianyu:
- physical kit / finished product sales
- transaction should remain within platform rules where required

## 12. First Development Goal

Build a safe MVP without custom PCB:

Transmitter MVP:
- ESP32-S3 dev board
- high-brightness LED + MOSFET
- button
- optional OLED
- NTP time
- protocol v1 encoder
- OOK optical modulation

Receiver MVP:
- ESP32 dev board
- photodiode/light sensor
- frame capture
- decoder
- serial print decoded payload

Acceptance test:
- transmitter sends one complete frame repeatedly
- receiver decodes the frame at 1–3 meters indoors
- CRC passes
- timestamp and transmitter ID are displayed
- Python decoder can decode captured test vectors
