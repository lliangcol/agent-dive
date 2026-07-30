# RAG Agent Demo

这是一个无外部依赖的最小 RAG 示例，展示内置语料切块、词袋向量、余弦相似度检索、来源保留和回答格式化。

## 立即运行

```bash
python examples/rag-agent-demo/rag.py "What is an AI agent?"
```

Python 3.10+ 即可运行。示例不会调用真实嵌入模型或 LLM；`generate()` 直接返回最高分文本并列出检索上下文，因此输出只是可观察的教学结果，不是生成质量证明。

## 核心边界

- `DEFAULT_CHUNKS` 是公开教学文本，不导入本地或私有文档。
- `tokenize()` 仅处理英文和数字；不适合作为中文检索器。
- `retrieve()` 要求 `top_k >= 0`，按余弦分数降序返回。
- 生产使用时应替换嵌入、切分和生成逻辑，并单独评测召回率、引用正确性和提示注入风险。
