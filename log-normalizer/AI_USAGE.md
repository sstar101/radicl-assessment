# AI Usage Disclosure

## Tools Used

- **Cursor** (AI-assisted IDE with Claude) for this implementation

## What AI Was Used For

- Project scaffolding and module layout based on the exercise README and SCHEMA.md
- RFC 3164 syslog and CEF extension parsing logic
- Windows Event Log JSON field extraction and schema mapping rules
- TCP server boilerplate with threading and line-delimited reads
- Unit and integration test structure
- RUN.md and this disclosure document

## What Was Written / Verified Manually

- Mapping priority rules (e.g., auth-related syslog events map to `event.type=start` even when `act=allow`)
- Sentinel value handling (`-`, empty strings, `S-1-0-0`)
- Timestamp normalization to millisecond UTC matching expected output
- Per-line format detection rationale
- Test assertions against all six sample files and `expected/sample-output.ndjson`

## Integration Choices

- **Python 3.11+** with stdlib only for fast iteration and easy JSON handling
- **Per-line format detection** to support mixed syslog/JSON on one connection
- **Separate parsers and mappers** for testability without TCP
- **Optional fields omitted** from NDJSON output when absent (rather than `null`)
