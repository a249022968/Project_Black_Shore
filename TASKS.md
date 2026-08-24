# Development Backlog

[English](TASKS.md) | [简体中文](TASKS.zh-CN.md)

## P0 — Repository and protocol
- [x] Create repository scaffold
- [x] Choose software/hardware/documentation licenses
- [x] Write root README
- [x] Define protocol v1 binary layout
- [x] Implement CRC32C
- [x] Generate canonical test vectors
- [x] Implement Python encoder CLI
- [x] Implement Python decoder CLI
- [x] Add Python tests
- [x] Add C++ protocol library
- [x] Add C++ host/unit tests
- [x] Add CI

## P1 — Optical transmitter MVP
- [ ] ESP32-S3 PlatformIO target
- [ ] GPIO OOK driver
- [ ] Manchester encoder
- [ ] frame scheduler
- [ ] sequence counter
- [ ] NTP time source
- [ ] transmitter ID persistence
- [ ] serial debug status
- [ ] safe default bitrate

## P1 — Optical receiver MVP
- [ ] comparator/digital input prototype
- [ ] edge timestamp ring buffer
- [ ] Manchester decoder
- [ ] sync finder
- [ ] frame parser
- [ ] CRC verification
- [ ] serial decoded payload

## P2 — UX
- [ ] OLED status screen
- [ ] ambient LED animation
- [ ] push button controls
- [ ] web configuration UI
- [ ] captive portal provisioning

## P2 — Hardware
- [ ] transmitter schematic
- [ ] receiver schematic
- [ ] PCB design
- [ ] BOM
- [ ] enclosure CAD
- [ ] thermal/current validation

## P3 — Productization
- [ ] manufacturing test firmware
- [ ] serial number provisioning
- [ ] product self-test
- [ ] packaging BOM
- [ ] assembly guide
- [ ] warranty/after-sales docs
- [ ] release artifact automation
