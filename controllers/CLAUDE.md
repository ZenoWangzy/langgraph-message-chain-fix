[根目录](../CLAUDE.md) > **controllers**

---

# Controllers 模块 - API 路由层

---

## 模块职责

处理 HTTP/WebSocket 请求的入口层，负责：
- 请求参数解析与验证
- 调用 Service 层业务逻辑
- 返回统一格式响应
- WebSocket 连接生命周期管理

---

## 入口与启动

本模块无独立入口，由 `main.py` 通过 `include_router()` 挂载。

```python
# main.py
app.include_router(user_router)   # /user/*
app.include_router(chat_router)   # /chat/*
```

---

## 对外接口

### user.py - 用户相关接口

| 端点 | 方法 | 描述 | 认证 |
|------|------|------|------|
| `/user/user_login` | POST | 微信小程序登录 | 无 |
| `/user/upload_image` | POST | 头像图片上传 | 无 |
| `/user/get_openid` | GET | 测试 token 解析 | JWT |

#### 登录接口详情

```python
# 请求体
{
    "code": "微信登录 code",
    "avatar": "头像 URL",
    "nickname": "用户昵称"
}

# 响应体
{
    "code": 200,
    "msg": "SUCCESS",
    "data": {
        "avatar": "...",
        "nickname": "...",
        "usertoken": "JWT token"
    }
}
```

### chat.py - 对话相关接口

| 端点 | 方法 | 描述 | 认证 |
|------|------|------|------|
| `/chat/send_message` | WebSocket | 与 AI 模型对话 | JWT (Header) |

#### WebSocket 通信协议

```python
# 客户端发送
{
    "sessionId": "会话 ID",
    "content": "用户消息"
}

# 服务端响应 (流式)
{"role": "tool", "content": "工具描述"}
{"role": "tool_result", "content": {"工具名": "结果"}}
{"role": "assistant", "content": "模型回复内容"}
{"role": "end", "content": "模型回复结束", "code": 200}
```

---

## 关键依赖与配置

```python
# 路由配置
router = APIRouter(
    prefix='/user',      # 路径前缀
    tags=['用户相关的接口']  # Swagger 分组
)

# 依赖注入
from database import get_session           # 数据库会话
from state_graph import get_tool_list_ws   # MCP 工具缓存
from jwt_create import get_current_user    # JWT 认证
```

---

## 数据模型

参见 [schemas/](../schemas/CLAUDE.md) 模块

---

## 测试与质量

### 测试方式

1. 使用 FastAPI Swagger UI 进行接口测试
2. 使用 `test_debug.py` 进行 WebSocket 连接测试
3. 使用 Postman/curl 测试 HTTP 接口

### 参数校验

- 使用 Pydantic `BaseModel` 进行请求体验证
- 自定义 `@field_validator` 进行字段校验
- 全局异常处理器处理 `RequestValidationError`

---

## 常见问题 (FAQ)

**Q: WebSocket 如何传递 JWT Token?**
A: 在 WebSocket 连接的 Header 中添加 `Authorization: Bearer <token>`

**Q: 图片上传的限制是什么?**
A: 最大 10MB，仅支持 jpeg/png/webp 格式

---

## 相关文件清单

```
controllers/
  __init__.py      # 模块初始化
  user.py          # 用户路由 (/user/*)
  chat.py          # 对话路由 (/chat/*)
```

---

## 变更记录 (Changelog)

### 2026-02-25
- 初始化模块文档
