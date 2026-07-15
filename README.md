# TCM RAG Customer Service

中医智能客服系统，基于 RAG（检索增强生成）实现中医知识问答。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Pinia |
| 后端 | FastAPI + LangChain + Celery |
| Embedding / Reranker | BGE Services（独立部署，Sentence-Transformers + FastAPI） |
| 向量库 | Qdrant |
| 缓存/队列 | Redis |
| LLM | DeepSeek |
| 可观测 | Prometheus + Grafana + OpenTelemetry |
| 部署 | Docker Compose |

## 快速开始

### 前置条件

- Docker & Docker Compose
- BGE 模型文件放在 `bge-services/models/` 下（bge-small-zh-v1.5、bge-reranker-base）

### 启动

```bash
cp .env.example .env
# 编辑 .env 填入 API Key

docker-compose up -d
```

### 访问

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:3000 |
| API 文档 | http://localhost:8000/docs |
| BGE Services | http://localhost:8001 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 |

## 项目结构

```
├── frontend/            # Vue 3 前端
├── backend/             # FastAPI 后端
│   └── app/
│       ├── api/         # API 路由
│       ├── core/        # 配置、日志
│       ├── services/    # 检索、分块、向量存储
│       └── observability/  # OTel 集成
├── bge-services/        # BGE Embedding / Reranker 服务（独立部署）
├── seed_data/           # 种子知识库数据
├── docker/              # Prometheus/Grafana 配置
└── docker-compose.yml
```
