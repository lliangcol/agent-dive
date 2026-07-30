# MCP Demo

这是一个无外部依赖的最小 MCP 风格工具示例，展示声明式输入 schema、工具发现、调用封装、参数校验和结构化错误回传。

## 立即运行

```bash
python examples/mcp-demo/mcp_demo.py
```

内置 `get_weather`、`calculate` 和 `list_topics` 三个只读工具。天气数据是静态 mock；计算器使用 AST 节点白名单、表达式长度限制和指数上限，不调用 `eval()`。

## 协议边界

- `list_tools()` 返回 MCP 风格的 `inputSchema`。
- `mcp_call()` 演示调用和错误 envelope，但没有实现 JSON-RPC、stdio/SSE/HTTP 传输、初始化握手或真实 MCP SDK。
- 额外参数采用宽松透传，最终仍由 Python 函数签名拒绝不支持的参数。
- 示例不读写文件、不执行 shell、不访问网络，也不代表完整 MCP 兼容性测试。
