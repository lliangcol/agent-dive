# Examples

This directory contains independently runnable teaching examples and plans for future integrations. The Python examples use minimal dependencies to demonstrate one core pattern each; they are not production frameworks and do not imply that external services were verified with real credentials.

## Example List

| Example | Status | Target |
|---|---|---|
| `minimal-agent` | Runnable | Local toy Agent Loop, plus an optional Anthropic SDK integration that requires real credentials |
| `tool-calling-demo` | Runnable | Tool registration, validation, error passback, logging, and parallel dispatch |
| `rag-agent-demo` | Runnable | Pure-Python bag-of-words vectors, cosine retrieval, and source-aware answer formatting |
| `mcp-demo` | Runnable | MCP-style tool schemas, call envelopes, and read-only tools; no real MCP transport |
| `java-integration-demo` | Planned | Java / Spring Boot integration boundaries, logging, permissions, and error handling |

Run every example that has no external dependency:

```bash
python examples/minimal-agent/agent.py "What is 3 + 4?"
python examples/tool-calling-demo/demo.py
python examples/tool-calling-demo/parallel_demo.py
python examples/rag-agent-demo/rag.py "What is an AI agent?"
python examples/mcp-demo/mcp_demo.py
```
