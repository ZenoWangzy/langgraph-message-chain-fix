# Travel-Agent-FastAPI 项目文档

> 微信小程序旅游规划智能体 FastAPI 后端服务

---

## 项目愿景

构建一个基于 LangGraph 状态图的旅游规划智能体后端，为微信小程序用户提供：
- 智能旅游攻略生成（基于通义千问 qwen3-max 模型）
- 景点信息搜索与天气查询（MCP 工具集成）
- 地图路线规划（腾讯地图 API）
- WebSocket 实时流式对话体验

---

## 架构总览

```
+-------------------+     WebSocket      +------------------+
|   微信小程序客户端  | <----------------> |   FastAPI 服务    |
+-------------------+                    +------------------+
                                                  |
                     +----------------------------+----------------------------+
                     |                            |                            |
              +-------------+             +---------------+            +----------------+
              |  User Router |             |  Chat Router  |            |   Core 层       |
              |  /user/*     |             |  /chat/*      |            |   middleware   |
              +-------------+             +---------------+            |   response     |
                     |                            |                    +----------------+
                     v                            v
              +-------------+             +---------------+
              |  UserService|             |  ChatService  |
              +-------------+             +---------------+
                     |                            |
                     +------------+---------------+
                                  |
                    +-------------+-------------+
                    |                           |
             +-------------+           +------------------+
             |  PostgreSQL |           |   LangGraph       |
             |  (SQLModel) |           |   StateGraph      |
             +-------------+           +------------------+
                                              |
                                    +---------+---------+
                                    |                   |
                             +-------------+    +----------------+
                             |  LLM        |    |  MCP Tools     |
                             |  通义千问    |    |  高德地图/搜索  |
                             +-------------+    +----------------+
```

### 技术栈

| 层级 | 技术 |
|------|------|
| Web 框架 | FastAPI + Uvicorn |
| LLM 框架 | LangChain + LangGraph |
| LLM 模型 | 通义千问 qwen3-max (阿里云 DashScope) |
| 工具协议 | MCP (Model Context Protocol) |
| 数据库 | PostgreSQL + SQLModel ORM |
| 会话管理 | LangGraph Checkpoint (PostgreSQL) |
| 认证 | JWT (python-jose) |
| 前端通信 | WebSocket (流式输出) |

---

## 模块结构图

```mermaid
graph TD
    A["(根) travel-agent-fastapi"] --> B["controllers/"]
    A --> C["services/"]
    A --> D["models/"]
    A --> E["schemas/"]
    A --> F["core/"]
    A --> G["doc/"]

    B --> B1["user.py - 用户路由"]
    B --> B2["chat.py - 对话路由"]

    C --> C1["chat.py - 对话服务"]

    D --> D1["user.py - 用户模型"]
    D --> D2["conversations_list.py - 会话模型"]

    E --> E1["user.py - 请求验证"]

    F --> F1["response.py - 统一响应"]
    F --> F2["middleware.py - 中间件"]

    G --> G1["readme.txt - 依赖说明"]
    G --> G2["database_readme.txt - 数据库说明"]

    click B1 "#controllers" "查看控制器模块"
    click C1 "#services" "查看服务模块"
    click D "#models" "查看数据模型"
    click F "#core" "查看核心模块"
```

---

## 模块索引

| 模块路径 | 职责描述 | 入口文件 | 关键依赖 |
|----------|----------|----------|----------|
| `/` (根) | 应用入口与配置 | `main.py` | FastAPI, Uvicorn |
| `controllers/` | API 路由层 | `chat.py`, `user.py` | FastAPI Router |
| `services/` | 业务逻辑层 | `chat.py` | LangGraph, SQLModel |
| `models/` | 数据库模型 | `user.py`, `conversations_list.py` | SQLModel |
| `schemas/` | 请求验证模型 | `user.py` | Pydantic |
| `core/` | 核心基础设施 | `response.py`, `middleware.py` | FastAPI |
| `doc/` | 文档与说明 | - | - |

---

## 运行与开发

### 环境要求

- Python >= 3.13
- PostgreSQL 数据库
- uv 包管理器

### 安装依赖

```bash
uv sync
```

### 环境变量配置

在项目根目录创建 `.env` 文件：

```env
# 数据库配置
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=agent
DB_URI=postgresql://postgres:your_password@localhost:5432/agent

# 微信小程序配置
APPID=your_wechat_appid
SECRET=your_wechat_secret

# JWT 配置
SECRET_KEY=your_secret_key
ALGORITHM=HS256
TOKEN_EXPIRE=120

# 阿里云 API
API_KEY=your_dashscope_api_key

# 腾讯地图
QQ_MAP_KEY=your_qq_map_key
```

### 启动服务

```bash
# 开发模式（热重载）
uv run python main.py

# 或使用 uvicorn
uv run uvicorn main:app --host 127.0.0.1 --port 4000 --reload
```

### API 文档

启动后访问：
- Swagger UI: http://127.0.0.1:4000/docs
- ReDoc: http://127.0.0.1:4000/redoc

---

## 测试策略

### 当前状态

- 测试文件: `test_debug.py` (WebSocket 连接测试)
- 覆盖率: 未配置自动化测试

### 建议改进

1. 添加 pytest 单元测试框架
2. 为 `services/chat.py` 添加业务逻辑测试
3. 为 `controllers/` 添加接口集成测试
4. Mock MCP 工具调用进行隔离测试

---

## 编码规范

### 项目约定

1. **路由层** (`controllers/`): 只处理请求解析与响应，不包含业务逻辑
2. **服务层** (`services/`): 核心业务逻辑，与 LangGraph 状态机交互
3. **模型层** (`models/`): SQLModel ORM 定义，与数据库表一一对应
4. **统一响应**: 使用 `core/response.py` 的 `response()` 函数

### 代码风格

- 使用 Python 3.13+ 类型注解
- 异步函数优先 (`async/await`)
- 依赖注入使用 FastAPI 的 `Depends()`

---

## AI 使用指引

### 关键文件快速定位

| 需求 | 文件路径 |
|------|----------|
| 修改对话流程 | `state_graph.py` |
| 调整 Prompt | `model_prompt.py` |
| 添加新工具 | `tool.py` (MCP) 或 `state_graph.py` (@tool 装饰器) |
| 新增 API 接口 | `controllers/` + `services/` |
| 数据库变更 | `models/` + `database.py` |

### 常见任务

1. **添加新的 MCP 工具**: 在 `tool.py` 的 `MultiServerMCPClient` 配置中添加
2. **修改 AI Prompt**: 编辑 `model_prompt.py` 中的 `prompt` 变量
3. **调整状态机流程**: 修改 `state_graph.py` 的 `StateGraph` 定义
4. **新增数据表**: 在 `models/` 创建模型，并在 `main.py` 启动时自动建表

### 已知问题

- WebSocket token 校验返回 "401" 字符串而非标准错误响应
- 工具调用时存在并发限制 (`semaphore = asyncio.Semaphore(1)`)

---

## 变更记录 (Changelog)

### 2026-02-25
- 初始化 AI 上下文文档
- 完成项目架构扫描与文档生成
