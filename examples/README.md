# Examples

本目录保存可独立运行的教学示例和后续集成规划。现有 Python 示例均以最小依赖展示一个核心模式；它们不是生产框架，也不代表外部服务已经通过真实凭据验证。

## 示例清单

| 示例 | 状态 | 目标 |
|---|---|---|
| `minimal-agent` | 可运行 | 本地玩具 Agent Loop；另含需 Anthropic SDK 和真实凭据的可选接入示例 |
| `tool-calling-demo` | 可运行 | 工具注册、校验、错误回传、日志和并发调度 |
| `rag-agent-demo` | 可运行 | 纯 Python 词袋向量、余弦检索和带来源的回答格式化 |
| `mcp-demo` | 可运行 | MCP 风格的工具 schema、调用封装和只读工具；不实现真实 MCP 传输层 |
| `java-integration-demo` | 规划中 | Java / Spring Boot 集成边界、日志、权限和错误处理 |

运行全部无外部依赖的示例：

```bash
python examples/minimal-agent/agent.py "What is 3 + 4?"
python examples/tool-calling-demo/demo.py
python examples/tool-calling-demo/parallel_demo.py
python examples/rag-agent-demo/rag.py "What is an AI agent?"
python examples/mcp-demo/mcp_demo.py
```
