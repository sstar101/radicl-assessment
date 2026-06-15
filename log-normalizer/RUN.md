# Running the Log Normalizer Service

## Prerequisites

- Python 3.11 or later (stdlib only — no pip dependencies)

## Start the Server

From the `log-normalizer/` directory:

```bash
python main.py --port 5044
```

Options:

| Flag | Default | Description |
|------|---------|-------------|
| `--port` | `5044` | TCP port to listen on |
| `--output` | `-` (stdout) | Output sink: `-` for stdout or a file path |

Example with file output:

```bash
python main.py --port 5044 --output normalized.ndjson
```

## Format Detection

Format is detected **per line**:

- Line starts with `{` → NDJSON (Windows Event Log)
- Otherwise → RFC 3164 syslog (optionally with CEF payload)

This supports mixed-format senders on a single TCP connection.

## Testing

### Unit tests

```bash
cd log-normalizer
python -m unittest discover -s tests -v
```

### Send samples over TCP

**PowerShell** (server must be running in another terminal):

```powershell
python main.py --port 5044
# In another terminal:
.\scripts\send_samples.ps1 -Port 5044
```

**Manual (PowerShell)**:

```powershell
# JSON — minify to one line
$json = Get-Content ..\samples\json\sample-1.json -Raw | ConvertFrom-Json | ConvertTo-Json -Compress -Depth 20
$client = New-Object System.Net.Sockets.TcpClient("127.0.0.1", 5044)
$writer = New-Object System.IO.StreamWriter($client.GetStream())
$writer.WriteLine($json)
$writer.Flush()
$client.Close()

# Syslog
Get-Content ..\samples\syslog\sample-1.log | ForEach-Object {
  $c = New-Object System.Net.Sockets.TcpClient("127.0.0.1", 5044)
  $w = New-Object System.IO.StreamWriter($c.GetStream())
  $w.WriteLine($_)
  $w.Flush()
  $c.Close()
}
```

Compare output against `expected/sample-output.ndjson` for JSON samples 1 and 2.

## Error Handling

- Malformed lines are logged to **stderr**; the server does not crash
- Empty lines are skipped
- Each TCP connection is handled in a separate thread

## Future Improvements

With more time: connection limits, read/write timeouts, backpressure via bounded queues, metrics, and TLS support.
