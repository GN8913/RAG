# RAG 智能客服系统实施计划

## Context

为集团旗下两家医馆构建智能客服系统，解决客服团队(4人)服务2万+私域用户的效率问题。日均500+咨询中60%为重复问题。项目从零搭建，无外部系统连接，使用模拟数据，优先保证RAG流程完整。

**技术栈**: Qdrant(6333端口) + Python FastAPI + LangChain + DeepSeek + Vue3 + Docker
**可观测**: OpenTelemetry采集LangChain链路 + Prometheus + Grafana
**异步任务**: Celery + Redis

## 关键决策

| 决策 | 选择 | 理由 |
|------|------|------|
| Embedding模型 | BAAI/bge-small-zh-v1.5 (384维, ~100MB) | 中文效果好，启动快，质量达到large版95%+ |
| Reranker | BAAI/bge-reranker-base | Cross-Encoder重排序，与embedding配套 |
| BM25实现 | 内存rank_bm25 + jieba分词 | MVP简单，数据量小内存无压力 |
| 意图分类MVP | FAQ嵌入相似度匹配(>0.9命中) | 避免加载额外BERT模型，效果等价 |
| 数据存储 | JSON文件 + 内存结构 | MVP无数据库依赖，后续换PostgreSQL |
| LLM | DeepSeek (deepseek-chat) | 兼容OpenAI SDK, base_url=https://api.deepseek.com/v1 |
| 可观测 | OpenTelemetry + Prometheus + Grafana | LangChain原生OTel回调, 标准技术栈 |
| 异步任务 | Celery + Redis | 离线处理日志采样、定时AI-人工回复对比 |

## 项目结构

```
/Users/futing/ccproject/RAG/
├── docker-compose.yml          # 8服务: qdrant, redis, backend, celery-worker, celery-beat, frontend, prometheus, grafana
├── .env
├── .gitignore
├── docker/
│   ├── prometheus/
│   │   └── prometheus.yml      # scrape FastAPI /metrics
│   └── grafana/
│       └── dashboards/         # RAG仪表板JSON
├── seed_data/                  # 模拟数据
│   ├── faq.json                # 20-30条FAQ
│   ├── medicine_instructions.json  # 10-15种常用中药
│   ├── tongue_diagnosis.json   # 20种舌象特征
│   ├── chat_logs.json          # 15-20条脱敏对话
│   └── patient_profiles.json   # 5-6个患者画像
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI入口, startup事件加载+索引, 挂载OTel中间件
│       ├── config.py           # pydantic-settings读.env
│       ├── celery_app.py       # Celery实例配置
│       ├── api/v1/
│       │   ├── chat.py         # POST /chat, /chat/stream
│       │   ├── work_order.py   # 工单CRUD
│       │   ├── feedback.py     # 反馈收集
│       │   └── admin.py        # 重建索引, 统计
│       ├── services/
│       │   ├── rag_pipeline.py     # 核心编排: 分类→检索→重排→prompt→生成 (OTel span)
│       │   ├── document_loader.py  # 加载seed_data JSON
│       │   ├── splitter.py         # 递归分割(中文标点分隔符)
│       │   ├── embeddings.py       # BGE模型封装(query加前缀)
│       │   ├── vector_store.py     # Qdrant客户端(collection管理+搜索)
│       │   ├── bm25_retriever.py   # jieba分词+BM25Okapi
│       │   ├── hybrid_retriever.py # 加权融合(0.6向量+0.4BM25)
│       │   ├── reranker.py         # Cross-Encoder重排top-5
│       │   ├── intent_classifier.py # FAQ嵌入相似度快速匹配
│       │   ├── llm_service.py      # DeepSeek调用(超时15s,异常降级FAQ)
│       │   ├── prompt_builder.py   # 动态Prompt组装(知识+患者画像)
│       │   ├── patient_service.py  # 模拟患者画像查询
│       │   ├── work_order_service.py   # 自动生成工单
│       │   ├── rate_limiter.py     # Redis令牌桶(10次/分钟)
│       │   └── feedback_service.py # 反馈记录+采样对比
│       ├── tasks/                  # Celery异步任务
│       │   ├── __init__.py
│       │   ├── sampling.py         # 每日采样AI-人工回复对比
│       │   └── maintenance.py      # 索引健康检查, 过期数据清理
│       ├── observability/
│       │   ├── __init__.py
│       │   ├── otel_setup.py       # OpenTelemetry初始化(TracerProvider, Exporter)
│       │   ├── langchain_callback.py # LangChain OTel回调处理器
│       │   └── metrics.py          # Prometheus指标定义(Counter/Histogram)
│       ├── schemas/            # Pydantic请求/响应模型
│       └── core/               # 异常定义, 日志配置
└── frontend/
    ├── Dockerfile              # 多阶段: node构建 + nginx服务
    └── src/
        ├── components/
        │   ├── ChatWindow.vue      # 主聊天容器
        │   ├── MessageBubble.vue   # 消息气泡(支持markdown)
        │   ├── MessageInput.vue    # 输入区
        │   ├── SourcePanel.vue     # 可折叠引用来源
        │   ├── WorkOrderModal.vue  # 工单确认弹窗
        │   ├── FeedbackButtons.vue # 点赞/踩
        │   └── TypingIndicator.vue # 输入中动画
        ├── composables/
        │   ├── useChat.ts          # 发送逻辑
        │   └── useStreaming.ts     # SSE流式接收
        ├── stores/chatStore.ts     # Pinia状态管理
        └── api/index.ts            # axios封装
```

## RAG Pipeline 核心流程

```
用户提问
  → 1. 意图分类: FAQ嵌入相似度>0.9 → 直接返回缓存答案(省40%延迟)
  → 2. 混合检索: Qdrant向量(top-20) + BM25关键词(top-20) → 加权融合
  → 3. Cross-Encoder重排: 对候选排序取top-5
  → 4. 拉取患者画像(如有patient_id)
  → 5. 动态Prompt组装(知识块+患者信息+回答要求)
  → 6. DeepSeek生成(15s超时, 异常降级到FAQ最佳匹配)
  → 7. 置信度评估: 重排分数均值 + 回复完整性 → <0.7触发转人工
  → 返回: {answer, sources, confidence, needs_escalation, work_order}
每一步都有OTel Span, 通过LangChain回调自动采集→Prometheus→Grafana
```

## 可观测架构

```
FastAPI (OTel middleware)
  └── LangChain (OTel CallbackHandler)
        ├── Span: rag_pipeline.answer
        │   ├── Span: intent_classify
        │   ├── Span: hybrid_retrieve (vector + bm25)
        │   ├── Span: rerank
        │   ├── Span: llm_generate
        │   └── Span: confidence_assess
        └── 自动采集: 每步耗时, token用量, 检索命中数, 置信度分布

OTel Collector (OTLP/gRPC export)
  → Prometheus (scrape /metrics)
  → Grafana (仪表板: QPS, P50/P99延迟, 检索命中率, 转人工率, LLM token消耗, 错误率)

自定义Prometheus指标 (observability/metrics.py):
- rag_requests_total{intent, escalated}  (Counter)
- rag_request_duration_seconds (Histogram)
- rag_retrieval_hit_count (Histogram)
- rag_confidence_score (Histogram)
- llm_tokens_total{type=prompt|completion} (Counter)
- llm_fallback_total (Counter)
- rate_limit_hits_total (Counter)
- work_order_created_total{urgency} (Counter)

告警规则 (Prometheus):
- 错误率 > 5% → 飞书webhook告警
- LLM P99延迟 > 10s
- 转人工率突增 > 30%
```

## Celery 异步任务

```
Celery Beat 定时调度:
├── 每日凌晨2点: sampling.run_daily_sampling()
│   - 随机抽取前一天20条AI回答
│   - 与人工回复/FAQ标准答案做相似度对比
│   - 写入 feedback_analysis.json 供优化参考
│
├── 每日凌晨3点: maintenance.check_index_health()
│   - 检查Qdrant collection状态
│   - 统计文档数/向量数
│
└── 每30分钟: maintenance.sync_feedback_to_seed()
    - 将高评分的新对话写入chat_logs.json
    - 标记为可重新索引(admin手动触发)
```

## Docker Compose 服务(8个)

| 服务 | 镜像 | 端口 | 说明 |
|------|------|------|------|
| qdrant | qdrant/qdrant:latest | 6333,6334 | 向量库, volume持久化 |
| redis | redis:7-alpine | 6379 | 限流计数器 + Celery broker/backend |
| backend | build ./backend | 8000 | FastAPI, /metrics暴露给Prometheus |
| celery-worker | build ./backend | - | Celery worker, 同backend镜像不同启动命令 |
| celery-beat | build ./backend | - | Celery beat调度器 |
| frontend | build ./frontend | 3000 | Vue3 SPA, nginx反向代理/api到backend |
| prometheus | prom/prometheus | 9090 | 刮取backend /metrics |
| grafana | grafana/grafana | 3001 | 预配仪表板, 数据源prometheus |

## 实施阶段(9步)

### Phase 1: 项目脚手架 + Docker环境
- 创建 `.env`, `.gitignore`, `docker-compose.yml`(8服务)
- 创建 `backend/Dockerfile`, `requirements.txt`
- 创建 `frontend/Dockerfile`, `package.json`, `vite.config.ts`
- 创建 `docker/prometheus/prometheus.yml`
- 创建 `docker/grafana/dashboards/rag-dashboard.json`
- **验证**: `docker compose up` 全部服务启动, Qdrant/Redis健康

### Phase 2: 种子数据 + 文档加载 + Embedding + Qdrant索引
- 编写5个 `seed_data/*.json` 文件
- 实现 `config.py`, `document_loader.py`, `splitter.py`, `embeddings.py`, `vector_store.py`
- `main.py` startup事件: 加载→分割→嵌入→写入Qdrant(幂等)
- **验证**: Qdrant REST API确认collection创建+向量数量正确

### Phase 3: 核心RAG Pipeline
- 实现 `bm25_retriever.py`, `hybrid_retriever.py`, `reranker.py`
- 实现 `prompt_builder.py`, `llm_service.py`(DeepSeek)
- 实现 `rag_pipeline.py` 编排器
- **验证**: 脚本测试 "六味地黄丸有什么副作用？" 返回合理回答

### Phase 4: 意图分类 + FAQ快速通道
- 实现 `intent_classifier.py`(FAQ嵌入相似度匹配)
- 集成到 `rag_pipeline.py`
- **验证**: "你们几点开门？" 命中FAQ缓存, 日志显示 `fast_path=True`

### Phase 5: 患者画像 + 动态Prompt
- 实现 `patient_service.py`, `models/domain.py`
- 更新 `prompt_builder.py` 渲染患者信息
- **验证**: 带 `patient_id=pat_001` 提问, 回答引用张先生病史

### Phase 6: FastAPI路由 + Schema + 异常处理
- 实现全部 `schemas/`, `api/v1/` 路由
- 实现 `core/exceptions.py`, `core/logging_config.py`
- **验证**: curl测试全部7个API端点

### Phase 7: 可观测 (OpenTelemetry + Prometheus + Grafana)
- 实现 `observability/otel_setup.py`: TracerProvider + OTLP Exporter(或直接Prometheus exporter)
- 实现 `observability/langchain_callback.py`: LangChain OTel CallbackHandler, 每个pipeline步骤自动创建Span
- 实现 `observability/metrics.py`: 自定义Prometheus Counter/Histogram指标
- `main.py` 挂载OTel中间件 + 暴露 `/metrics` 端点(prometheus_fastapi_instrumentator)
- 配置Prometheus刮取 + Grafana仪表板
- 配置飞书webhook告警规则
- **验证**: Grafana仪表板看到 QPS/延迟/检索命中/置信度分布/转人工率

### Phase 8: Celery异步任务 + 限流 + 降级 + 工单
- 实现 `celery_app.py`, `tasks/sampling.py`, `tasks/maintenance.py`
- 实现 `rate_limiter.py`(Redis令牌桶), `work_order_service.py`, `feedback_service.py`
- 集成置信度评估和自动转人工逻辑
- **验证**: 快速11请求→429; 无意义问题→自动创建工单; celery beat日志确认定时任务触发

### Phase 9: Vue3前端
- 脚手架→API层→类型→Store→组件(逐个)
- nginx反向代理 `/api/*` 到 backend:8000
- SSE流式接收实现
- **验证**: 浏览器 `localhost:3000` 完整对话流程

## 已确认

- **LLM**: DeepSeek (deepseek-chat)，`ChatOpenAI` 设置 `base_url=https://api.deepseek.com/v1`
- **Celery异步任务**: 每日采样对比 + 索引健康检查
- **可观测**: OpenTelemetry采集LangChain链路 + Prometheus + Grafana仪表板 + 飞书告警

## 验证方案

1. **单元测试**: `test_rag_pipeline.py` 测试完整检索+生成流程
2. **API测试**: curl测试所有端点，确认请求/响应格式正确
3. **可观测验证**: Grafana仪表板确认QPS/延迟/检索命中/置信度分布指标正常采集
4. **端到端测试**: 浏览器打开前端，完整对话→查看引用→提交反馈→触发转人工
5. **限流测试**: 快速发送11条消息，确认第11条返回429
6. **降级测试**: 停掉DeepSeek，确认系统回退到FAQ匹配，错误率指标上升+告警触发
