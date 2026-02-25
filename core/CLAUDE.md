[根目录](../CLAUDE.md) > **core**

---

# Core 模块 - 核心基础设施

---

## 模块职责

提供全局基础设施：
- 统一响应格式
- 全局异常处理中间件
- 参数校验异常处理器

---

## 入口与启动

在 `main.py` 中注册：

```python
# 注册全局异常处理中间件
app.middleware("http")(gloglobal_middleware)

# 注册全局参数校验器
app.add_exception_handler(RequestValidationError, validation_exception_handler)
```

---

## 对外接口

### response.py - 统一响应

```python
def response(
    data: Any = None,       # 返回数据
    code: int = 200,        # HTTP 状态码
    msg: Any = 'SUCCESS'    # 提示消息
) -> JSONResponse:
    ...
```

**响应格式:**

```json
{
    "code": 200,
    "msg": "SUCCESS",
    "data": { ... }
}
```

### middleware.py - 中间件

#### gloglobal_middleware()

全局异常捕获中间件，将未处理异常转换为 500 响应。

```python
async def gloglobal_middleware(request: Request, call_next: Any):
    try:
        return await call_next(request)
    except Exception as err:
        return response([], 500, str(err))
```

#### validation_exception_handler()

参数校验异常处理器，将 Pydantic 错误转换为友好消息。

```python
async def validation_exception_handler(request: Request, exc: Any):
    first_error = exc.errors()[0]
    msg = first_error['msg']
    if msg in ['Field required']:
        msg = '缺少必传参数'
    return response(code=422, msg=msg, data=[])
```

---

## 关键依赖

```python
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
```

---

## 测试与质量

### 测试场景

1. 触发 500 错误: 在 controller 中抛出异常
2. 触发 422 错误: 发送缺少字段的请求

---

## 常见问题 (FAQ)

**Q: 如何自定义错误码?**
A: 调用 `response()` 时传入 `code` 参数

**Q: 如何添加新的全局中间件?**
A: 在 `middleware.py` 中定义函数，并在 `main.py` 中注册

---

## 相关文件清单

```
core/
  __init__.py       # 模块初始化
  response.py       # 统一响应格式
  middleware.py     # 全局中间件
```

---

## 变更记录 (Changelog)

### 2026-02-25
- 初始化模块文档
