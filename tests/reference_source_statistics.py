"""Frozen findall-based source statistics oracle for differential tests."""
from __future__ import annotations

def reference_read_and_validate_baseline(
    config: dict[str, Any],
) -> tuple[bytes, str, list[str], dict[str, Any]]:
    source_path = ROOT / config["source_path"]
    raw = source_path.read_bytes()
    expected = config["expected_source"]
    actual_hash = sha256_bytes(raw)
    if actual_hash != expected["sha256"].upper():
        raise PipelineError(
            f"Source hash mismatch: expected {expected['sha256']}, got {actual_hash}"
        )
    if len(raw) != expected["bytes"]:
        raise PipelineError(
            f"Source size mismatch: expected {expected['bytes']}, got {len(raw)}"
        )
    if raw.startswith(b"\xef\xbb\xbf"):
        raise PipelineError("Source unexpectedly contains a UTF-8 BOM")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise PipelineError(f"Source is not strict UTF-8: {exc}") from exc
    crlf_count = text.count("\r\n")
    if crlf_count != expected["crlf_count"]:
        raise PipelineError(
            f"CRLF count mismatch: expected {expected['crlf_count']}, got {crlf_count}"
        )
    without_crlf = text.replace("\r\n", "")
    if "\r" in without_crlf or "\n" in without_crlf:
        raise PipelineError("Source contains a lone CR or LF")
    if not text.endswith("\r\n"):
        raise PipelineError("Source must end with CRLF")
    lines = text[:-2].split("\r\n")
    if len(lines) != crlf_count:
        raise PipelineError("Physical-line reconstruction failed")
    stats = {
        "path": config["source_path"],
        "sha256": actual_hash,
        "bytes": len(raw),
        "physical_lines": len(lines),
        "crlf_count": crlf_count,
        "characters_including_newlines": len(text),
        "characters_excluding_newlines": len(without_crlf),
        "blank_lines": sum(1 for line in lines if line == ""),
        "nonblank_lines": sum(1 for line in lines if line != ""),
        "han_characters": len(HAN_RE.findall(text)),
        "ends_with_crlf": True,
        "utf8_bom": False,
    }
    return raw, text, lines, stats
