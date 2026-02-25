[根目录](../CLAUDE.md) > **services**

---

# Services 模块 - 业务逻辑层

---

## 模块职责

核心业务逻辑处理层，负责：
- 与 LangGraph 状态机交互
- 调用 LLM 模型生成回复
- 管理会话持久化
- 处理流式输出

---

## 入口与启动

本模块无独立入口，由 `controllers/` 层调用。

---

## 对外接口

### chat.py - 对话服务

#### main_model()

核心对话函数，与 AI 模型进行流式对话。

```python
async def main_model(
    thread_id: str,      # 会话 ID (LangGraph thread)
    user_id: str,        # 用户 openid
    content: str,        # 用户消息内容
    session: Session,    # SQLModel 数据库会话
    tool_info: ToolInfo  # MCP 工具信息
) -> AsyncGenerator[dict[str, object], None]:
    ...
```

**返回事件类型:**

| role | content | 说明 |
|------|---------|------|
| `tool` | 工具描述字符串 | 模型决定调用工具 |
| `tool_result` | `{工具名: 结果}` | 工具执行完成 |
| `assistant` | 文本内容 | 模型生成的回复 |

#### storage_conversation()

存储会话记录到数据库。

```python
async def storage_conversation(
    thread_id: str,
    user_id: str,
    content: str,
    session: Session
) -> None:
    ...
```

---

## 关键依赖与配置

### LangGraph 状态管理

```python
# PostgreSQL 作为 Checkpoint 存储
async with (
    AsyncPostgresStore.from_conn_string(DB_URI) as store,
    AsyncPostgresSaver.from_conn_string(DB_URI) as checkpointer,
):
    await store.setup()
    await checkpointer.setup()
```

### 状态图调用

```python
# 获取编译后的状态图
state_state_graph = state_graph(checkpointer, store, prompt, tool_info)

# 配置会话 ID
config = {
    "configurable": {
        "thread_id": thread_id,
    }
}

# 流式执行
async for event in state_state_graph.astream(messages, config=config):
    # 处理事件...
```

---

## 数据模型

### ToolInfo (TypedDict)

```python
class ToolInfo(TypedDict):
    tools_by_name: dict[str, BaseTool]           # 工具名称 -> 工具实例
    llm_with_tools: Runnable[...]                # 绑定工具的 LLM
    all_tools: list[BaseTool]                    # 所有工具列表
```

---

## 测试与质量

### 调试方式

1. 在 `main_model()` 中添加 print 语句查看流式事件
2. 检查 PostgreSQL 中的 checkpoint 表查看状态持久化

### 已知问题

- 工具调用失败时返回异常信息而非优雅的错误提示

---

## 常见问题 (FAQ)

**Q: 如何添加新的对话处理逻辑?**
A: 修改 `state_graph.py` 中的状态节点定义

**Q: 会话历史存储在哪里?**
A: 两处: PostgreSQL (LangGraph checkpoint) + SQLModel (ConversationsList 表)

---

## 相关文件清单

```
services/
  __init__.py      # 模块初始化
  chat.py          # 对话服务
```

---

## 变更记录 (Changelog)

### 2026-02-25
- 初始化模块文档
