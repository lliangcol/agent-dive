# MCP Demo

This dependency-free minimal MCP-style tool example demonstrates declarative input schemas, tool discovery, call envelopes, parameter validation, and structured error passback.

## Run immediately

```bash
python examples/mcp-demo/mcp_demo.py
```

It includes three read-only tools: `get_weather`, `calculate`, and `list_topics`. Weather data is static mock data. The calculator uses an AST-node allowlist, an expression-length limit, and an exponent cap; it never calls `eval()`.

## Protocol boundaries

- `list_tools()` returns MCP-style `inputSchema` definitions.
- `mcp_call()` demonstrates call and error envelopes, but it does not implement JSON-RPC, stdio/SSE/HTTP transport, initialization handshakes, or a real MCP SDK.
- Extra parameters are passed through permissively and are ultimately rejected by the Python function signature when unsupported.
- The example does not read or write files, execute a shell, or access the network, and it is not proof of complete MCP compatibility.
