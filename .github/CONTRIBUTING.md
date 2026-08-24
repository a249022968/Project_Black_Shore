# Contributing / 贡献指南

Thank you for contributing to Project Black Shore. Search existing issues before opening a new one, and keep each pull request focused on one verifiable goal.

感谢参与 Project Black Shore。提交新 issue 前请先搜索现有内容，并保持每个 pull request 聚焦于一个可验证的目标。

## Development conventions / 开发约定

- Update both `protocol/SPEC.md` and `protocol/SPEC.zh-CN.md` before changing an on-wire protocol rule; then update Python, C++, and fixed vectors. / 修改线上协议规则前，先同步更新中英文规范，再更新 Python、C++ 和固定向量。
- Use C++17, `snake_case` for functions and variables, and `PascalCase` for types. / 使用 C++17；函数和变量采用 `snake_case`，类型采用 `PascalCase`。
- Keep code identifiers in English. Add Chinese or bilingual firmware comments where they improve maintainability. / 代码标识符使用英文；有助维护时加入中文或双语固件注释。
- Protected-band RF transmission, RF power-amplifier control, and regulatory bypasses are not accepted. / 不接受受保护频段射频发射、射频功放控制或规避安全法规的实现。
- New behavior requires tests proportional to its risk. / 新行为必须附带与风险相称的测试。
- User-facing documentation changes must keep English and Simplified Chinese content synchronized. / 面向用户的文档变更必须同步维护英文与简体中文内容。

Run before submitting / 提交前运行：

```bash
python -m unittest discover -s tests/python -v
cmake -S . -B build -DBLACK_SHORE_BUILD_TESTS=ON
cmake --build build
ctest --test-dir build --output-on-failure
pio run -d firmware/transmitter
pio run -d firmware/receiver
```
