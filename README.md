# Weather MCP Server

A Model Context Protocol (MCP) server that provides weather-related tools and resources, built with Python and FastMCP.

## Project Architecture Overview

### Core Components

#### 1. **Main Server (`weather.py`)**
The primary MCP server implementation that provides weather data through two main tools:

- **`get_alerts(state: str) -> str`**: Retrieves active weather alerts for a US state using the National Weather Service (NWS) API
- **`get_forecast(latitude: float, longitude: float) -> str`**: Fetches weather forecast for a specific location using NWS API

**Key Features:**
- Built with `FastMCP` from the `mcp` package
- Async HTTP requests using `httpx`
- Proper error handling and response formatting
- User-Agent headers for API compliance
- Structured data parsing from NWS GeoJSON responses

#### 2. **MCP Logger (`mcp_logger.py`)**
A stdio proxy that logs all communication between the host (Cline) and the weather MCP server.

**Architecture:**
```
Host (Cline) <--stdin/stdout--> mcp_logger.py <--stdin/stdout--> weather.py
                                      |
                                 mcp_traffic.log
```

**Features:**
- Bidirectional traffic logging with timestamps
- JSON parsing and pretty-printing for readability
- Session tracking with start/end markers
- Multi-threaded I/O forwarding
- Error resilience with proper cleanup

#### 3. **Configuration Files**

- **`mcp.json`**: MCP server configuration specifying how to run the server
  ```json
  {
    "mcpServers": {
      "weather": {
        "command": "uv",
        "args": [
          "--directory",
          "c:\\Users\\Lenovo\\Desktop\\myprojects\\weather",
          "run",
          "mcp_logger.py"
        ]
      }
    }
  }
  ```

- **`pyproject.toml`**: Python project configuration with dependencies
  ```toml
  [project]
  name = "weather"
  version = "0.1.0"
  description = "Add your description here"
  readme = "README.md"
  requires-python = ">=3.13"
  dependencies = [
    "httpx>=0.28.1",
    "mcp[cli]>=1.26.0",
  ]
  ```

- **`uv.lock`**: Dependency lock file managed by uv package manager

#### 4. **Supporting Files**

- **`main.py`**: Simple entry point (currently minimal)
- **`.gitignore`**: Standard Python project ignore patterns
- **`.python-version`**: Python version specification
- **`mcp_traffic.log`**: Generated log file of MCP communications

### Dependencies

**Core Dependencies:**
- `httpx>=0.28.1`: Async HTTP client for API requests
- `mcp[cli]>=1.26.0`: Model Context Protocol implementation with CLI tools

**Transitive Dependencies (via uv.lock):**
- `anyio`, `httpcore`: Async I/O foundations
- `pydantic`, `pydantic-core`: Data validation and settings management
- `jsonschema`, `referencing`: JSON schema validation
- `cryptography`, `pyjwt`: Security and authentication
- `starlette`, `uvicorn`: Web server components
- `typer`, `rich`: CLI interface and rich output

### API Integration

The server integrates with the **National Weather Service (NWS) API**:

- **Base URL**: `https://api.weather.gov`
- **Authentication**: None required (public API)
- **Rate Limits**: Follows NWS API guidelines
- **Data Format**: GeoJSON responses

**Endpoints Used:**
1. `/alerts/active/area/{state}` - Active alerts by state code
2. `/points/{latitude},{longitude}` - Grid points for location
3. `/gridpoints/{office}/{gridX},{gridY}/forecast` - Forecast data

### Design Patterns

1. **Async/Await Pattern**: All API calls use async/await for non-blocking I/O
2. **Dependency Injection**: FastMCP handles tool registration and lifecycle
3. **Proxy Pattern**: Logger acts as transparent proxy with logging
4. **Factory Pattern**: `make_nws_request()` function creates consistent API requests
5. **Formatter Pattern**: `format_alert()` and forecast formatting functions

### Error Handling Strategy

- Graceful degradation when API requests fail
- User-friendly error messages
- Proper HTTP status code handling
- Timeout configuration (30 seconds)
- JSON parsing with fallbacks

### Logging Strategy

- **Session-based logging**: Each MCP session creates a new log section
- **Directional logging**: Distinguishes between host→server and server→host traffic
- **JSON formatting**: Pretty-prints JSON messages for readability
- **Error capture**: Includes stderr output from the server process
- **Timestamping**: ISO format timestamps with millisecond precision

### Development Setup

**Prerequisites:**
- Python 3.13+
- uv package manager
- Git

**Installation:**
```bash
uv sync
```

**Running the Server:**
```bash
uv run weather.py
```

**Testing with MCP Logger:**
```bash
uv run mcp_logger.py
```

### Project Structure

```
weather/
├── weather.py              # Main MCP server implementation
├── mcp_logger.py          # MCP communication logger
├── main.py                # Simple entry point
├── mcp.json              # MCP server configuration
├── pyproject.toml        # Python project configuration
├── uv.lock               # Dependency lock file
├── README.md             # This file
├── .gitignore            # Git ignore patterns
├── .python-version       # Python version specification
└── mcp_traffic.log      # Generated log file
```

### Future Enhancements

1. **Additional Weather Tools**:
   - Current conditions
   - Historical data
   - Radar imagery
   - Air quality index

2. **Improved Error Handling**:
   - Retry logic for failed requests
   - Circuit breaker pattern
   - Better rate limiting

3. **Caching Layer**:
   - Redis or in-memory cache
   - TTL-based expiration
   - Cache invalidation strategies

4. **Testing**:
   - Unit tests for API functions
   - Integration tests with mock NWS responses
   - Load testing for concurrent requests

5. **Monitoring**:
   - Health check endpoints
   - Performance metrics
   - Usage statistics

### Security Considerations

- User-Agent header for API compliance
- Input validation for state codes and coordinates
- Timeout configuration to prevent hanging requests
- No sensitive data storage or transmission

### Performance Characteristics

- Async I/O for concurrent requests
- Connection pooling via httpx
- Minimal data transformation overhead
- Efficient JSON parsing

This architecture provides a robust foundation for a weather MCP server that can be extended with additional features while maintaining reliability and performance.