# Original User Draft — Project Black Shore v0.1.0

[English](ORIGINAL_DRAFT.md) | [简体中文](ORIGINAL_DRAFT.zh-CN.md)

This file preserves the important concepts from the original project plan for historical reference.

## Name
黑岸 (Black Shore)

## Original one-line description
一个开源的、个人化的、持续运行的星际信号信标，使用 ESP32 + Si5351 发射包含脉冲星坐标和数字签名的信号，供外星文明验证发射源。

## Original goals
- 可验证、持续运行的家用星际信标
- 三重签名：质数 367 + 脉冲星坐标图 + SHA256 时间值
- hardware/software open source
- originally proposed 1420.40575177 MHz hydrogen line

## Original signal frame
[preamble][prime signature][pulsar map][time hash][CRC32]

- preamble: 367 bits
- prime signature: 9 bits, binary 367
- pulsar image: 367 x 367 = 134,689 bits
- time hash: 256 bits SHA256
- checksum: 32 bits CRC32

## Original pulsar-map idea
- select 30 strong pulsars
- map to Galactic coordinate system
- use polar/stereographic-like projection into 367x367 bitmap

## Original time idea
Every 10 minutes obtain UTC time and calculate SHA256("367" + UTC string).

## Original candidate stack
- ESP32-S3 16MB flash
- Si5351A
- RF power stage originally listed as 2SC3357 / RA30H0608M
- 1420 MHz antenna concept
- GPS: NEO-6M / BN-880
- PlatformIO + Arduino
- GitHub + GitHub Actions

## Original milestones
- v0.1.0 2026 Q3 project initialization
- v0.2.0 2026 Q4 core firmware
- v0.3.0 2027 Q1 hardware prototype
- v0.4.0 2027 Q2 integration test
- v1.0.0 2027 Q3 official release

## Original ethical note
The concept acknowledged METI risks and proposed transparency around those risks.

## Important revision note
The original RF implementation is not the current implementation target. See PROJECT_CONTEXT.md for the safe v1 direction.
