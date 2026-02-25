# LangGraph Message Chain Bug Fix

修复 LangGraph 消息链错误：`An assistant message with "tool_calls" must be followed by tool messages`

## 问题描述

错误信息：
```
Error code: 400 - {'error': {'message': '<400> InternalError.Algo.InvalidParameter: An assistant message with "tool_calls" must be followed by tool messages responding to each "tool_call_id". The following tool_call_ids did not have response messages: message[9].role'}}
```

## 根本原因

原代码每次调用 `call_llm` 都在消息列表前插入 `SystemMessage`：
```python
messages = [SystemMessage(content=prompt)] + state["messages"]
```

这导致消息链断裂，`AIMessage(tool_calls)` 后面不是 `ToolMessage`，而是被插入的 `SystemMessage`。

## 修复内容

### 1. `call_llm`: 避免重复添加 SystemMessage
```python
# 修复后
messages = state["messages"]
if not messages or not isinstance(messages[0], SystemMessage):
    messages = [SystemMessage(content=prompt)] + messages
```

### 2. `route_logic`: 使用 isinstance 安全检查
```python
# 修复后
last_message = state["messages"][-1]
if isinstance(last_message, AIMessage) and last_message.tool_calls:
    return "call_tool"
```

### 3. `call_tool`: ToolMessage 添加 name 属性
```python
ToolMessage(
    content=content,
    tool_call_id=tool_call["id"],
    name=tool_call["name"],  # 添加工具名称
)
```

## 使用方法

直接用 `state_graph.py` 替换原项目中的同名文件。

## 验证

修复后消息链正确：
```
[0] SystemMessage
[1] HumanMessage
[2] AIMessage tool_calls=['call_1']
[3] ToolMessage tool_call_id=call_1
[4] AIMessage
[5] HumanMessage
[6] AIMessage tool_calls=['call_2']
[7] ToolMessage tool_call_id=call_2
[8] AIMessage
```

## License

MIT
