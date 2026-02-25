[根目录](../CLAUDE.md) > **models**

---

# Models 模块 - 数据库模型层

---

## 模块职责

定义 SQLModel ORM 模型，与 PostgreSQL 数据库表映射：
- 用户数据模型
- 会话列表模型

---

## 数据模型

### User - 用户表

```python
class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True, index=True)
    avatar: str = Field(nullable=False)              # 头像 URL
    nickname: str = Field(nullable=False)           # 昵称
    openid: str = Field(nullable=False, unique=True, index=True)  # 微信 openid
```

**对应 SQL:**

```sql
CREATE TABLE user (
    id SERIAL PRIMARY KEY,
    avatar VARCHAR NOT NULL,
    nickname VARCHAR NOT NULL,
    openid VARCHAR NOT NULL UNIQUE
);
CREATE INDEX idx_user_openid ON user(openid);
```

### ConversationsList - 会话列表表

```python
class ConversationsList(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True, index=True)
    user_id: str = Field(index=True)                # 用户 openid
    thread_id: str = Field(index=True)              # LangGraph thread ID
    title: str = Field()                            # 会话标题 (首条消息)
    created_at: date = Field(default_factory=date.today)  # 创建日期
```

**对应 SQL:**

```sql
CREATE TABLE conversationslist (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    thread_id VARCHAR NOT NULL,
    title VARCHAR NOT NULL,
    created_at DATE DEFAULT CURRENT_DATE
);
CREATE INDEX idx_conversationslist_user_id ON conversationslist(user_id);
CREATE INDEX idx_conversationslist_thread_id ON conversationslist(thread_id);
```

---

## 数据库连接

参见 [database.py](../database.py):

```python
DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

def init_db():
    SQLModel.metadata.create_all(engine)  # 自动建表
```

---

## 关键依赖

```python
from sqlmodel import SQLModel, Field
from datetime import date
```

---

## 测试与质量

### 数据库迁移

当前使用 `SQLModel.metadata.create_all()` 自动建表，无迁移工具。

**建议**: 集成 Alembic 进行数据库版本管理。

---

## 常见问题 (FAQ)

**Q: 如何添加新字段?**
A: 在模型类中添加 Field，重启服务自动建表 (仅新增字段)

**Q: 修改已有字段怎么办?**
A: 需要手动执行 SQL 或使用 Alembic 迁移

---

## 相关文件清单

```
models/
  __init__.py              # 模块初始化
  user.py                  # User 模型
  conversations_list.py    # ConversationsList 模型
```

---

## 变更记录 (Changelog)

### 2026-02-25
- 初始化模块文档
