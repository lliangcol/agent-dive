# AgentDive 优化总结

基于 `deep-research-report.md` 的持续改进记录。
详细过程见 `CONTINUOUS_OPTIMIZATION_LOG.md`，任务跟踪见 `IMPLEMENTATION_PLAN.md`。

---

## 当前状态（2026-07-30，第 14 轮）

| 指标 | 值 |
|------|-----|
| 测试数量 | **302 个**（从 0 开始） |
| 代码覆盖率 | **100%**（7 个文件：`scripts/check-agent-dive.py` + 6 个 examples Python 文件，共 815 语句） |
| 覆盖率范围 | `--cov=scripts --cov=examples` |
| 覆盖率门槛（pytest + CI） | 100%（分阶段：0% → 70% → 95% → 100%） |
| CI 矩阵 | Python 3.10 / 3.11 / 3.12，3 并行 job |
| 安全扫描 | gitleaks（全历史 fetch-depth: 0） |
| 可运行示例 | 6 个（Agent Loop、ToolRegistry、并发调度、RAG、Anthropic SDK 接入、MCP 风格工具服务） |
| 项目校验通过 | 9 个（`python scripts/check-agent-dive.py`) |

---

## 已完成的关键改进

### 1. 校验脚本强化（`scripts/check-agent-dive.py`）

**`load_json()` 异常处理**
- 之前：JSON 损坏时抛出原始 Python traceback
- 之后：`ValueError` 包含文件路径、行列号、具体错误（如 `meta.json:3:1: invalid JSON: ...`）

**`check_placeholders()` 模式扩展**
- 新增 8 个检测模式，涵盖：PowerShell 变量替换产物、英文/中文骨架说明、`To be replenished.`、`待补。`、`待填写`
- 以上模式覆盖了此前通过校验的真实残留占位文本

**`_rel()` 辅助函数**
- 路径在 ROOT 之外时（如单元测试 `tmp_path`）安全降级为绝对路径，错误信息对 CI 和本地均友好

### 2. 学习笔记骨架清理

清理 4 个项目（`colbymchenry__codegraph`、`NousResearch__hermes-agent`、`JuliusBrussee__caveman`、`safishamsi__graphify`）共 **42 个文件**中的骨架占位文本。

### 3. 测试体系建立与扩展

| 测试文件 | 测试数 | 覆盖内容 |
|----------|--------|----------|
| `tests/test_check_agent_dive.py` | 83 | 表格/JSON/占位符、项目与进度契约、Markdown 围栏与标题、双语索引覆盖、目录反向索引、main()/runpy |
| `tests/test_minimal_agent.py` | 24 | agent.py 工具函数、路由逻辑、主循环、负数与精确词数、工具异常捕获、subprocess、runpy `__main__` |
| `tests/test_minimal_agent_sdk.py` | 23 | SDK 工具循环、非 `tool_use` 停止原因、错误 `is_error` 标记、main() 错误/成功路径、runpy |
| `tests/test_tool_calling_demo.py` | 31 | ToolRegistry 注册/执行/严格数值强制/额外参数拒绝/错误回传/深拷贝日志、main()、runpy |
| `tests/test_parallel_demo.py` | 18 | dispatch_parallel 顺序保证/错误回传/边界、日志集成、main()、runpy `__main__` |
| `tests/test_rag_demo.py` | 42 | tokenize、cosine_sim、embed_corpus、retrieve 排序与负 `top_k` 边界、generate、run_rag、main()/runpy |
| `tests/test_mcp_demo.py` | 81 | schema 类型/枚举/容器校验、只读工具、AST 计算器资源边界、MCP 风格调用封装、main()/runpy |
| **合计** | **302** | |

**覆盖率技术细节**：`sys.exit(main())` 在 `if __name__ == "__main__":` 块中，subprocess 测试无法被 pytest-cov 追踪。通过 `runpy.run_path(str(_SCRIPT), run_name="__main__")` 在进程内执行，实现 100% 覆盖。agent.py 的 `__main__` 块不调用 `sys.exit()`，直接用 runpy + capsys 断言输出。

### 4. CI/CD 增强（`.github/workflows/ci.yml`）

| 改进项 | 时间 |
|--------|------|
| Python 矩阵：3.11 → 3.10/3.11/3.12 | 第 1 轮 |
| 新增 pytest + pytest-cov 步骤 | 第 2 轮 |
| gitleaks secret-scan job（全历史扫描） | 第 3 轮 |
| 覆盖率 XML artifact 上传（retention 14 天） | 第 4 轮 |
| Examples smoke test（exit 0 验证） | 第 7 轮 |
| 覆盖率门槛 95% → 100% | 第 9 轮 |
| `--cov=examples` 扩展 + `parallel_demo.py` smoke test | 第 11 轮 |

### 5. 可运行示例

**`examples/minimal-agent/agent.py`**（第 5 轮，无外部依赖）
- 完整 Agent Loop：用户输入 → 工具选择 → 工具执行 → 上下文积累 → 终止
- `MAX_STEPS=5` 防无限循环；工具异常捕获；Python 3.10+ 即运行
- 24 个测试，含负数路由、精确词数和 subprocess 端到端验证

**`examples/tool-calling-demo/demo.py`**（第 6 轮，无外部依赖）
- `ToolRegistry` 完整实现：参数声明（`Param` / `ToolSpec` dataclass）、类型强制转换、必填检查、错误回传（结构化 `{"error": ..., "type": ...}`）、执行日志（含 latency）
- 31 个测试，覆盖注册、执行、严格数值强制、参数拒绝、错误和日志隔离全路径

**`examples/minimal-agent/agent_sdk.py`**（第 8 轮，需 `pip install anthropic`）
- 将 agent.py 的 toy router 替换为 Anthropic SDK tool_use 真实调用
- `import anthropic` 置于 `main()` 内，模块可在无包时导入（方便 mock 测试）
- API Key 缺失或包未安装时：`sys.exit(1)` + stderr 清晰提示
- 23 个测试，全部使用 `MagicMock` client，无需真实 API Key

**`examples/rag-agent-demo/rag.py`**（第 12 轮，无外部依赖）
- 完整 RAG pipeline：`tokenize` → `cosine_sim` → `embed_corpus` → `retrieve` → `generate`
- 嵌入：bag-of-words TF 向量 + 余弦相似度，纯 `math` + `collections.Counter`，无 numpy/模型
- 内置 6 个 AI Agent 主题语料块（Agent、RAG、工具调用、记忆、规划、嵌入）
- `generate()` 标注了生产替换点（"replace with real LLM call"）
- 42 个测试，覆盖 tokenize/cosine_sim/retrieve/generate 所有路径，含零范数和负 `top_k` 边界

**`examples/tool-calling-demo/parallel_demo.py`**（第 11 轮，无外部依赖）
- 演示 "parallel tool use" 模式：LLM 在单次响应中返回多个工具调用，`ThreadPoolExecutor` 并发执行
- `dispatch_parallel(registry, calls, *, max_workers)` 通过 `as_completed` 收集结果并按原始索引排序回传
- 从 `demo.py` 动态导入 `ToolRegistry`（`importlib.util`），无需 package 安装
- 18 个测试，覆盖顺序保证、错误回传、边界条件、日志集成、runpy `__main__`

**`examples/mcp-demo/mcp_demo.py`**（第 13 轮，无外部依赖）
- MCP 风格 `inputSchema`、工具发现、调用 envelope、结构化错误和三个只读 mock 工具
- 计算器使用 AST 节点白名单、表达式长度限制和指数上限，不执行 `eval()`
- 81 个测试，覆盖 schema 类型/枚举/容器、数学节点与资源边界、调用和错误全路径

### 6. 文档与版本库清理

- `CONTRIBUTING.en.md`：修复 `master` → `main` 翻译漂移
- `.gitignore`：新增 `.tmp-*`、`.coverage`、`coverage.xml`、`htmlcov/`
- `.tmp-translation-cache.json`（753 KB）：移出 git 跟踪

---

## 运行方式

```bash
# 安装测试依赖
pip install pytest pytest-cov

# 运行全套测试（含覆盖率检查，门槛 100%）
python -m pytest tests/ -v

# 运行内容校验脚本
python scripts/check-agent-dive.py

# 编译检查（语法验证）
python -m compileall -q scripts examples tests

# 运行可运行示例
python examples/minimal-agent/agent.py "What is 3 + 4?"
python examples/tool-calling-demo/demo.py
python examples/tool-calling-demo/parallel_demo.py
python examples/rag-agent-demo/rag.py "What is an AI agent?"
python examples/mcp-demo/mcp_demo.py

# Anthropic SDK 示例（需安装包和设置 Key）
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...
python examples/minimal-agent/agent_sdk.py "What is 12 + 30?"
```

---

## 未完成事项

| 事项 | 原因 / 状态 |
|------|-------------|
| 声明式 schema（`jsonschema`） | 引入新外部依赖；重构量适中；建议独立 PR |
| 性能基线（`hyperfine`） | 依赖外部工具；校验脚本毫秒级完成，不紧迫 |
| agent_sdk.py 真实 API 集成验证 | 需要真实 `ANTHROPIC_API_KEY`；本地无法自动化 |
| 完整 MCP 传输与 SDK 集成 | 当前示例只实现 MCP 风格 schema 和调用封装，不宣称协议兼容 |
| 双语语义一致性自动校验 | 已检查顶层英文索引的项目覆盖；正文语义差异仍需人工审查 |

---

## 后续建议

1. **声明式 schema**：`jsonschema` 替代 `check_project` 中的手写字段校验，提升可维护性；建议独立 PR
2. **双语一致性校验**：在现有顶层项目覆盖检查之外，逐步增加关键状态字段的结构化对照
3. **真实集成验证**：在具备显式凭据预算和隔离环境后，验证 Anthropic SDK 示例与真实 MCP 传输实现
