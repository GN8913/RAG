# BGE Services

基于 Sentence-Transformers + FastAPI 的 BGE 模型推理服务，提供文本向量化（Embedding）和文档重排序（Rerank）API。

 ## 项目结构
  
  bge-services/
  ├── app.py              # FastAPI 服务（/health, /v1/embeddings, /v1/rerank）
  ├── requirements.txt    # Python 依赖
  ├── Dockerfile           # Docker 镜像（python:3.11-slim + PyTorch CPU）
  ├── docker-compose.yml   # 一键启动编排
  ├── .dockerignore        # 构建排除
  └── models/              # 模型文件（不动）

## 模型

| 模型 | 类型 | 说明 |
|------|------|------|
| `bge-small-zh-v1.5` | Embedding | BERT 4 层，hidden_size=512，输出 512 维归一化向量 |
| `bge-reranker-base` | Cross-Encoder | XLM-RoBERTa 12 层，hidden_size=768，用于文档重排序 |

模型文件存放在 `models/` 目录下，构建镜像时一并打包。

## 快速启动

```bash
docker compose up -d
```

# 停止
  docker compose down
  

  镜像大小约 6GB（含两个模型 ~2.2GB），首次构建耗时约 10
  分钟，后续启动秒级。如果需要推送到 registry，运行 docker compose push。

首次构建需下载 PyTorch CPU 版及依赖，并打包模型文件（约 2.2GB），耗时约 10 分钟。后续启动秒级。

服务默认监听 `http://localhost:8000`。

## API

### GET /health

健康检查，返回模型加载状态。

```bash
curl localhost:8000/health
```

### POST /v1/embeddings

文本向量化，输入可以是单条文本或文本列表，返回归一化向量。

```bash
# 单条
curl -X POST localhost:8000/v1/embeddings \
  -H 'Content-Type: application/json' \
  -d '{"input": "你好世界"}'

# 批量
curl -X POST localhost:8000/v1/embeddings \
  -H 'Content-Type: application/json' \
  -d '{"input": ["你好世界", "人工智能技术"]}'
```

响应格式兼容 OpenAI Embedding API。

### POST /v1/rerank

文档重排序，给定查询和文档列表，按相关性从高到低返回。

```bash
curl -X POST localhost:8000/v1/rerank \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "什么是人工智能",
    "documents": ["人工智能是研究使计算机模拟人类智能的学科",
      "今天天气很好",
      "AI技术包括机器学习、深度学习等"],
    "top_k": 3,
    "return_documents": true
  }'
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | string | 是 | 查询文本 |
| `documents` | string[] | 是 | 待排序文档列表 |
| `top_k` | int | 否 | 返回前 N 条结果 |
| `return_documents` | bool | 否 | 是否在结果中返回原文，默认 false |


返回
```
{"results":[
  {"index":0,"score":8.220127,"text":"人工智能是研究使计算机模拟人类智能的学科"},
  {"index":2,"score":3.630835,"text":"AI技术包括机器学习、深度学习等"},
  {"index":1,"score":-10.194065,"text":"今天天气很好"}
]}
```