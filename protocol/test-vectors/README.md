# Canonical Protocol v1 Test Vectors / Protocol v1 规范测试向量

`v1.json` is the normative machine-readable vector set. Each `frame_hex` string is the exact complete frame, including sync and stored CRC32C. Matching `.hex` files are convenient copies for CLI use; line endings and whitespace are ignored.

The vector values are intentionally fixed. If a deliberate incompatible protocol change is required, add a new versioned vector set instead of silently updating v1 expectations.

`v1.json` 是权威的机器可读测试向量集。每个 `frame_hex` 字符串都是包含同步字和已存储 CRC32C 的完整精确帧。对应的 `.hex` 文件用于方便 CLI 操作；其中的换行与空白会被忽略。

这些向量值被有意固定。若确实需要不兼容的协议变更，应增加一组新的版本化向量，不得静默修改 v1 的期望值。
