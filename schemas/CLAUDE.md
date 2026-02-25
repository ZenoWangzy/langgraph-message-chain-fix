[根目录](../CLAUDE.md) > **schemas**

---

# Schemas 模块 - 请求验证模型

---

## 模块职责

定义 Pydantic BaseModel 用于：
- HTTP 请求体验证
- 参数格式校验
- 自动生成 OpenAPI 文档

---

## 数据模型

### UserLoginValidate - 用户登录请求

```python
class UserLoginValidate(BaseModel):
    code: str       # 微信登录 code
    avatar: str     # 头像 URL
    nickname: str   # 用户昵称

    @field_validator("code", "avatar", "nickname", mode='before')
    @classmethod
    def check_not_empty(cls, v: Any, info: Any) -> Any:
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{info.field_name}必填")
        return v
```

**请求示例:**

```json
{
    "code": "071Abc2D3efG4H1",
    "avatar": "https://example.com/avatar.png",
    "nickname": "旅行者"
}
```

**校验规则:**
- 所有字段必填
- 不能为空字符串或纯空格

---

## 关键依赖

```python
from pydantic import BaseModel, field_validator
from typing import Any
```

---

## 测试与质量

### 验证方式

1. FastAPI 自动校验并返回 422 错误
2. 使用 Swagger UI 测试边界情况

### 错误响应

```json
{
    "code": 422,
    "msg": "code必填",
    "data": []
}
```

---

## 常见问题 (FAQ)

**Q: 如何添加新的请求模型?**
A: 创建新的 BaseModel 类，并在 controller 中作为参数类型使用

**Q: 如何自定义错误消息?**
A: 在 `@field_validator` 中抛出 `ValueError`

---

## 相关文件清单

```
schemas/
  __init__.py      # 模块初始化
  user.py          # 用户相关 Schema
```

---

## 变更记录 (Changelog)

### 2026-02-25
- 初始化模块文档
