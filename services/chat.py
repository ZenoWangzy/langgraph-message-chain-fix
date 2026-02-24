from sqlmodel import Session, select
from state_graph import ToolInfo
from langchain_core.messages import AIMessageChunk, ToolMessage, HumanMessage, AIMessage

import os
from state_graph import state_graph

from dotenv import load_dotenv
from typing import AsyncGenerator, Any
from models.conversations_list import ConversationsList
from langgraph.store.postgres.aio import AsyncPostgresStore
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from model_prompt import prompt, map_prompt
from tool_list import TOOL_LIST

DB_URI = str(os.getenv("DB_URI"))

# 和模型对话
""""
thread_id:会话id
user_id：用户id，openid
content：用户的问题
session：会话
tool_info：工具数据
"""

async def main_model(
    thread_id: str, user_id: str, content: str, session: Session, tool_info: ToolInfo
) -> AsyncGenerator[dict[str, object], None]:
    # print("111")
    # 存储会话
    await storage_conversation(thread_id, user_id, content, session)
    # 数据库连接，建表
    async with (
        AsyncPostgresStore.from_conn_string(DB_URI) as store,
        AsyncPostgresSaver.from_conn_string(DB_URI) as checkpointer,
    ):
        await store.setup()
        await checkpointer.setup()
        # 连接图形api构建器
        state_state_graph = state_graph(checkpointer, store, prompt, tool_info)
        # 创建会话id
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }
        # 创建问题
        messages = {"messages": [HumanMessage(content=content)]}
        # 开始流式输出
        async for event in state_state_graph.astream(messages, config=config):  # type: ignore
            # 处理状态更新事件
            if "messages" in event:
                for message in event["messages"]:
                    # 处理工具调用
                    if isinstance(message, AIMessage) and message.tool_calls:
                        for call in message.tool_calls:
                            tool_name = call["name"]
                            desc = TOOL_LIST.get(tool_name, "未知工具")
                            if desc != "未知工具":
                                yield {"role": "tool", "content": desc}
                    # 处理工具执行结果
                    elif isinstance(message, ToolMessage):
                        yield {"role": "tool_result", "content": {message.name: message.content}}
                    # 处理模型回复
                    elif isinstance(message, AIMessage) and message.content:
                        yield {"role": "assistant", "content": message.content}



# 存储会话
async def storage_conversation(
    thread_id: str, user_id: str, content: str, session: Session
):
    # 查询是否存在会话
    conversation_list = select(ConversationsList).where(
        ConversationsList.user_id == user_id, ConversationsList.thread_id == thread_id
    )
    conversation_res = session.exec(conversation_list).first()
    if not conversation_res:
        conversation_storage = ConversationsList(
            user_id=user_id, thread_id=thread_id, title=content
        )
        session.add(conversation_storage)
        session.commit()