# Security Policy

## Reporting a Vulnerability

Please report security vulnerabilities by emailing security@agnos.dev.

Do not open a public GitHub issue for security vulnerabilities.

## Scope

Selah processes screenshots which may contain sensitive information. Security-relevant areas:

- **PII detection and redaction** (`src/ai.cyr`) — false negatives could leak sensitive data
- **MCP server** (`src/mcp.cyr`) — path traversal, input validation
- **SVG output** (`src/annotate.cyr`) — XSS prevention via `selah_xml_escape`
- **File I/O** (`src/history.cyr`, `src/fsutil.cyr`) — concurrent access, path handling
- **Image encoding from raw pixels** (`selah_encode_rgba`, `src/codec.cyr`; `selah_encode_ico`, `src/ico_enc.cyr`) —
  the size checks before a buffer is allocated; the caller's buffer, for an icon that of each picture, has to hold
  `w × h × 4` bytes, which selah cannot check
