# Architecture Decision Records — Initial Decisions

[English](DECISIONS.md) | [简体中文](DECISIONS.zh-CN.md)

## ADR-001: Optical-first instead of RF-first
Status: Accepted

Reason:
The original 1420 MHz concept creates significant legal, spectrum-protection, safety, and productization issues. The v1 product therefore uses visible/IR optical signaling.

## ADR-002: ESP32-S3 for transmitter
Status: Accepted

Reason:
Good ecosystem, USB, Wi-Fi, enough flash/RAM, strong maker adoption.

## ADR-003: PlatformIO + Arduino for MVP
Status: Accepted

Reason:
Low friction, easy reproduction, adequate for MVP. ESP-IDF migration remains possible later.

## ADR-004: Compact binary protocol, not 367x367 bitmap as primary payload
Status: Accepted

Reason:
The bitmap is too large and semantically ambiguous for a low-rate physical link. A compact versioned binary frame is easier to validate, test, transmit, and evolve.

## ADR-005: CRC32C for integrity, Ed25519 optional for authenticity
Status: Proposed

Reason:
CRC detects channel corruption. SHA256 alone is a hash, not a signature. Ed25519 can authenticate project/device identity when needed.
