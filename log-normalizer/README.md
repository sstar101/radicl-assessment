# Log Normalizer Service

TCP server that accepts RFC 3164 syslog and NDJSON (Windows Event Log), normalizes to a common schema, and emits NDJSON.

## Quick Start

```bash
cd log-normalizer
python main.py --port 5044
```

See [RUN.md](RUN.md) for full run and test instructions.

## Project Structure

```
log-normalizer/
├── main.py              # CLI entry point
├── server.py            # TCP listener
├── detector.py          # Per-line format detection and routing
├── schema.py            # NormalizedRecord dataclass
├── utils.py             # Timestamp, sentinel, serialization helpers
├── parsers/             # RFC 3164, CEF, Windows Event parsers
├── mappers/             # Schema mapping for each input format
├── tests/               # Unit and integration tests
└── scripts/             # Sample send helpers
```

## Format Detection

Per-line: lines starting with `{` are parsed as NDJSON; all others as RFC 3164 syslog.

## Output Schema

See [SCHEMA.md](../SCHEMA.md) in the repository root.

## AI Usage

See [AI_USAGE.md](AI_USAGE.md).
