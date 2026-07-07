# Shopkeeper Agent — 电商问数智能体

基于 **LangGraph** + **FastAPI** 的 Text-to-SQL 智能体，面向电商场景的自然语言数据查询系统。

## 架构

```
用户输入 → 关键词抽取 → 多路召回 → 召回合并 → 过滤 → 上下文补全 → SQL 生成 → 验证 → 校正 → 执行
```

- **多路召回**: 字段/指标向量检索 (Qdrant) + 字段取值全文检索 (Elasticsearch)
- **校验闭环**: SQL 生成后自动校验，有误时校正重试
- **SSE 流式**: 前端实时展示执行步骤和进度

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端框架 | FastAPI + Uvicorn |
| 智能体引擎 | LangGraph |
| 向量数据库 | Qdrant |
| 全文检索引擎 | Elasticsearch (IK 分词器) |
| Embedding | TEI (Text Embeddings Inference, bge-large-zh-v1.5) |
| LLM | 通义千问 qwen3-plus |
| 元数据库 | MySQL (meta) |
| 数仓 | MySQL (dw) |
| 前端 | React + Vite + Tailwind CSS |

## 快速开始

### 前置条件

- Python >= 3.14 (uv 管理)
- Docker (MySQL / Qdrant / Elasticsearch / TEI)
- Node.js + pnpm (前端)

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 LLM_API_KEY
```

### 2. 启动基础设施

```bash
cd docker
docker compose up -d mysql qdrant elasticsearch embedding
```

> ES 使用自定义构建的 IK 分词器镜像，首次启动需 `--build`

### 3. 初始化数据库

创建 `meta` 和 `dw` 两个数据库（utf8mb4），分别执行：

```bash
docker/mysql/meta.sql
docker/mysql/dw.sql
```

### 4. 安装并运行后端

```bash
uv sync
uv run python -m app.scripts.build_meta_knowledge -c conf/meta_config.yaml
uv run fastapi dev main.py
```

### 5. 启动前端

```bash
cd frontend
pnpm install
pnpm dev
```

前端访问 `http://localhost:5173`，API 文档访问 `http://localhost:8000/docs`。

## 项目结构

```
shopkeeper-agent/
├── app/
│   ├── agent/              # LangGraph 图定义与节点
│   ├── api/                # FastAPI 路由与依赖
│   ├── clients/            # 外部客户端 (MySQL/Qdrant/ES/TEI)
│   ├── conf/               # 配置模型
│   ├── core/               # 日志等基础设施
│   ├── entities/           # 业务实体
│   ├── models/             # ORM 模型
│   ├── repositories/       # 数据仓储
│   ├── scripts/            # CLI 脚本 (构建元数据等)
│   └── services/           # 业务服务
├── conf/                   # 应用配置
├── docker/                 # Docker Compose 与容器配置
├── frontend/               # React 前端
├── prompts/                # LLM 提示词模板
└── main.py                 # FastAPI 入口
```
