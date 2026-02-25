"""
测试 call_tool 函数的修复：确保每个 tool_call 都有对应的 ToolMessage 响应。

测试场景：
1. 工具不存在时生成包含错误信息的 ToolMessage
2. 工具执行抛出异常时生成包含错误信息的 ToolMessage
3. 工具正常执行时生成正常的 ToolMessage
4. 多个工具调用混合结果
"""

import asyncio
from unittest.mock import MagicMock
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import BaseTool

from state_graph import call_tool, AgentState, ToolInfo


class MockTool(BaseTool):
    """模拟工具类"""

    name: str = "mock_tool"
    description: str = "A mock tool for testing"

    def __init__(self, name: str = "mock_tool", should_fail: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.name = name
        self._should_fail = should_fail

    def _run(self, *args, **kwargs):
        if self._should_fail:
            raise RuntimeError("模拟工具执行失败")
        return "工具执行成功"

    async def _arun(self, *args, **kwargs):
        if self._should_fail:
            raise RuntimeError("模拟工具执行失败")
        return "工具执行成功"


async def test_tool_not_exists():
    """测试场景1: 工具不存在时生成错误 ToolMessage"""
    tool_info: ToolInfo = {
        "tools_by_name": {"existing_tool": MockTool(name="existing_tool")},
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }
    state: AgentState = {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[{"name": "non_existent_tool", "args": {}, "id": "call_123"}],
            )
        ]
    }
    result = await call_tool(state, tool_info)
    assert len(result["messages"]) == 1
    msg = result["messages"][0]
    assert isinstance(msg, ToolMessage)
    assert msg.tool_call_id == "call_123"
    assert "不存在" in msg.content or "未正确加载" in msg.content
    print("✅ 测试1通过: 工具不存在时正确生成错误 ToolMessage")


async def test_tool_execution_fails():
    """测试场景2: 工具执行失败"""
    tool_info: ToolInfo = {
        "tools_by_name": {
            "failing_tool": MockTool(name="failing_tool", should_fail=True)
        },
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }
    state: AgentState = {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[{"name": "failing_tool", "args": {}, "id": "call_456"}],
            )
        ]
    }
    result = await call_tool(state, tool_info)
    assert len(result["messages"]) == 1
    msg = result["messages"][0]
    assert msg.tool_call_id == "call_456"
    assert "执行失败" in msg.content
    print("✅ 测试2通过: 工具执行失败时正确生成错误 ToolMessage")


async def test_tool_execution_success():
    """测试场景3: 工具正常执行"""
    tool_info: ToolInfo = {
        "tools_by_name": {
            "success_tool": MockTool(name="success_tool", should_fail=False)
        },
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }
    state: AgentState = {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[{"name": "success_tool", "args": {}, "id": "call_789"}],
            )
        ]
    }
    result = await call_tool(state, tool_info)
    assert len(result["messages"]) == 1
    msg = result["messages"][0]
    assert msg.tool_call_id == "call_789"
    assert "工具执行成功" in msg.content
    print("✅ 测试3通过: 工具正常执行时正确生成 ToolMessage")


async def test_multiple_tool_calls():
    """测试场景4: 多个工具调用混合结果"""
    tool_info: ToolInfo = {
        "tools_by_name": {
            "success_tool": MockTool(name="success_tool", should_fail=False),
            "failing_tool": MockTool(name="failing_tool", should_fail=True),
        },
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }
    state: AgentState = {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {"name": "success_tool", "args": {}, "id": "call_001"},
                    {"name": "non_existent", "args": {}, "id": "call_002"},
                    {"name": "failing_tool", "args": {}, "id": "call_003"},
                ],
            )
        ]
    }
    result = await call_tool(state, tool_info)
    assert len(result["messages"]) == 3

    # 验证每个 ToolMessage
    assert result["messages"][0].tool_call_id == "call_001"
    assert "工具执行成功" in result["messages"][0].content

    assert result["messages"][1].tool_call_id == "call_002"
    assert (
        "不存在" in result["messages"][1].content
        or "未正确加载" in result["messages"][1].content
    )

    assert result["messages"][2].tool_call_id == "call_003"
    assert "执行失败" in result["messages"][2].content

    print("✅ 测试4通过: 多个工具调用混合场景正确处理")


async def run_all_tests():
    print("=" * 60)
    print("开始运行 call_tool 单元测试")
    print("=" * 60)

    await test_tool_not_exists()
    await test_tool_execution_fails()
    await test_tool_execution_success()
    await test_multiple_tool_calls()

    print("=" * 60)
    print("所有测试通过! ✅")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
