from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from jwt_create import get_current_user_ws, get_current_user
from typing import Dict
from database import get_session
from sqlmodel import Session, select
from state_graph import ToolInfo
from state_graph import get_tool_list_ws
from services.chat import main_model

router = APIRouter(prefix="/chat", tags=["和模型对话"])

# 和模型对话(为什么要用websocket，保证模型输出太多的话，中途不会被打断)
@router.websocket("/send_message")
async def send_message(
    websocket: WebSocket,
    session: Session = Depends(get_session),
    tool_info: ToolInfo = Depends(get_tool_list_ws),
):
    print("接受消息 ---- >>")
    # 建立对话连接
    await websocket.accept()
    # token校验
    user_id = await get_current_user_ws(websocket)
    print(f"接受消息 ---- >> userid {user_id}")
    if user_id == "401":
        return
    # 前端发送的数据格式
    """
    {'sessionId':'会话id','content':'发送给模型的问题'}
    """
    try:
        while True:
            # 循环接受前端消息
            data: Dict[str, str] = await websocket.receive_json()
            print("收到消息:", data)
            # 参数校验
            sessionId = data.get("sessionId", "").strip()
            content = data.get("content", "").strip()
            if not sessionId or not content:
                await websocket.send_json(
                    {"role": "end", "content": "sessionId和content必填", "code": 422}
                )
                continue
            # 调用对话
            # await main_model(sessionId, user_id, content, session, tool_info)
            try:
                async for event in main_model(
                    sessionId, user_id, content, session, tool_info
                ):
                    await websocket.send_json(event)
                # 模型回复结束
                await websocket.send_json(
                    {"role": "end", "content": "模型回复结束", "code": 200}
                )
            except Exception as err:  # type: ignore
                print(err)
                await websocket.send_json(
                    {"role": "end", "content": "出错了", "code": 500}
                )
    except WebSocketDisconnect as error:
        print("用户断开连接", error)
