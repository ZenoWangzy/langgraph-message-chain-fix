"""
模拟集成测试：验证 call_tool 修复在完整流程中的效果

此测试模拟 LangGraph 状态图的完整执行流程，验证：
1. 工具调用失败时不会导致消息序列损坏
2. 每个 tool_call 都有对应的 ToolMessage
3. 消息序列可以被 LLM 正确处理
"""

import asyncio
from unittest.mock import MagicMock, AsyncMock
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool

from state_graph import call_tool, AgentState, ToolInfo


class MockFailingTool(BaseTool):
    """模拟会失败的工具（模拟 MCP 工具加载失败或网络错误）"""

    name: str = "bailian_web_search"
    description: str = "搜索工具"

    def _run(self, *args, **kwargs):
        raise ConnectionError("无法连接到 MCP 服务器")

    async def _arun(self, *args, **kwargs):
        raise ConnectionError("无法连接到 MCP 服务器")


class MockSuccessTool(BaseTool):
    """模拟正常工作的工具"""

    name: str = "map_data"
    description: str = "地图数据工具"

    def _run(self, *args, **kwargs):
        return '{"points": [], "type": "route_polyline"}'

    async def _arun(self, *args, **kwargs):
        return '{"points": [], "type": "route_polyline"}'


async def test_scenario_original_bug():
    """
    测试原始 bug 场景：
    - 工具调用时工具不存在，导致 KeyError
    - 旧代码会抛出异常，不返回任何 ToolMessage
    - 消息序列损坏，下次调用 LLM 时触发 400 错误
    """
    print("\n" + "=" * 60)
    print("测试场景：原始 Bug - 工具不存在导致 KeyError")
    print("=" * 60)

    tool_info: ToolInfo = {
        "tools_by_name": {
            "map_data": MockSuccessTool(),
        },
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }

    # 模拟 LLM 返回的 AIMessage，包含一个不存在的工具调用
    state: AgentState = {
        "messages": [
            HumanMessage(content="帮我搜索大理的景点"),
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "bailian_web_search",  # 这个工具不存在
                        "args": {"query": "大理景点"},
                        "id": "call_missing_tool_001",
                    }
                ],
            ),
        ]
    }

    # 执行 call_tool
    result = await call_tool(state, tool_info)

    # 验证：即使工具不存在，也应该返回 ToolMessage
    assert "messages" in result
    assert len(result["messages"]) == 1

    tool_message = result["messages"][0]
    assert isinstance(tool_message, ToolMessage)
    assert tool_message.tool_call_id == "call_missing_tool_001"
    assert "不存在" in tool_message.content or "未正确加载" in tool_message.content

    print(f"✅ 工具不存在时正确处理")
    print(f"   ToolMessage 内容: {tool_message.content}")

    # 验证：消息序列完整性
    full_messages = state["messages"] + result["messages"]
    print(f"\n消息序列完整性检查:")
    print(f"   - HumanMessage: 1")
    print(f"   - AIMessage (with tool_calls): 1")
    print(f"   - ToolMessage (响应 tool_calls): {len(result['messages'])}")

    # 检查：每个 tool_call 都有对应的 ToolMessage
    ai_msg = [m for m in full_messages if isinstance(m, AIMessage)][0]
    tool_msgs = [m for m in full_messages if isinstance(m, ToolMessage)]

    for tool_call in ai_msg.tool_calls:
        matching_msgs = [tm for tm in tool_msgs if tm.tool_call_id == tool_call["id"]]
        assert len(matching_msgs) == 1, f"tool_call_id {tool_call['id']} 没有对应的 ToolMessage"

    print(f"✅ 所有 tool_call 都有对应的 ToolMessage")
    print(f"✅ 消息序列完整，可以安全传递给 LLM")


async def test_scenario_tool_execution_failure():
    """
    测试工具执行失败场景：
    - MCP 工具调用时网络错误
    - 工具抛出异常
    - 应该生成包含错误信息的 ToolMessage
    """
    print("\n" + "=" * 60)
    print("测试场景：工具执行失败 - 网络错误")
    print("=" * 60)

    tool_info: ToolInfo = {
        "tools_by_name": {
            "bailian_web_search": MockFailingTool(),
            "map_data": MockSuccessTool(),
        },
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }

    state: AgentState = {
        "messages": [
            HumanMessage(content="帮我规划大理旅游路线"),
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "bailian_web_search",
                        "args": {"query": "大理景点"},
                        "id": "call_search_001",
                    },
                    {
                        "name": "map_data",
                        "args": {"from_location": "25.8,100.2", "to_location": "25.7,100.1", "day": "第一天", "markers": []},
                        "id": "call_map_001",
                    },
                ],
            ),
        ]
    }

    result = await call_tool(state, tool_info)

    # 验证：两个工具调用都应该有响应
    assert len(result["messages"]) == 2

    # 第一个：执行失败
    msg1 = result["messages"][0]
    assert msg1.tool_call_id == "call_search_001"
    assert "执行失败" in msg1.content
    print(f"✅ 失败工具正确处理")
    print(f"   ToolMessage 内容: {msg1.content[:100]}...")

    # 第二个：执行成功
    msg2 = result["messages"][1]
    assert msg2.tool_call_id == "call_map_001"
    assert "route_polyline" in msg2.content
    print(f"✅ 成功工具正确处理")
    print(f"   ToolMessage 内容: {msg2.content[:100]}...")

    print(f"\n✅ 混合场景正确处理：部分失败不影响其他工具")


async def test_message_sequence_validation():
    """
    验证消息序列符合 LLM API 要求：
    - 每个 AIMessage 的 tool_calls 都有对应的 ToolMessage
    - tool_call_id 匹配
    """
    print("\n" + "=" * 60)
    print("测试场景：消息序列验证")
    print("=" * 60)

    tool_info: ToolInfo = {
        "tools_by_name": {
            "map_data": MockSuccessTool(),
        },
        "llm_with_tools": MagicMock(),
        "all_tools": [],
    }

    # 模拟真实对话流程
    state: AgentState = {
        "messages": [
            SystemMessage(content="你是一个旅游规划助手"),
            HumanMessage(content="帮我规划大理旅游"),
            AIMessage(
                content="好的，我来帮您规划",
                tool_calls=[
                    {"name": "map_data", "args": {}, "id": "call_001"},
                    {"name": "non_existent", "args": {}, "id": "call_002"},
                    {"name": "map_data", "args": {}, "id": "call_003"},
                ],
            ),
        ]
    }

    result = await call_tool(state, tool_info)

    # 构建完整消息序列
    full_messages = state["messages"] + result["messages"]

    # 验证：每个 tool_call_id 都有响应
    ai_messages_with_tool_calls = [
        m for m in full_messages if isinstance(m, AIMessage) and m.tool_calls
    ]

    all_tool_call_ids = set()
    for ai_msg in ai_messages_with_tool_calls:
        for tc in ai_msg.tool_calls:
            all_tool_call_ids.add(tc["id"])

    tool_messages = [m for m in full_messages if isinstance(m, ToolMessage)]
    responded_ids = {tm.tool_call_id for tm in tool_messages}

    print(f"   tool_call_ids 需要响应: {all_tool_call_ids}")
    print(f"   tool_call_ids 已响应: {responded_ids}")

    missing_ids = all_tool_call_ids - responded_ids
    assert len(missing_ids) == 0, f"缺少响应的 tool_call_ids: {missing_ids}"

    print(f"✅ 消息序列验证通过")
    print(f"   - 需要 {len(all_tool_call_ids)} 个 ToolMessage")
    print(f"   - 已生成 {len(responded_ids)} 个 ToolMessage")
    print(f"   - 无缺失的响应")


async def run_all_integration_tests():
    print("\n" + "=" * 60)
    print("LangGraph 工具调用修复 - 集成测试")
    print("=" * 60)

    try:
        await test_scenario_original_bug()
        await test_scenario_tool_execution_failure()
        await test_message_sequence_validation()

        print("\n" + "=" * 60)
        print("所有集成测试通过! ✅")
        print("=" * 60)
        print("\n修复验证总结:")
        print("1. ✅ 工具不存在时生成错误 ToolMessage（不会抛出 KeyError）")
        print("2. ✅ 工具执行失败时生成错误 ToolMessage（不会中断流程）")
        print("3. ✅ 每个 tool_call_id 都有对应的 ToolMessage")
        print("4. ✅ 消息序列完整，符合 LLM API 要求")
        print("\n结论：修复有效，不会再出现 400 - tool_call_ids did not have response messages 错误")

    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(run_all_integration_tests())
