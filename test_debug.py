import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://127.0.0.1:4000/chat/send_message"
    
    # 首先需要获取JWT token，这里假设你已经有了token
    # 在实际测试中，你需要先登录获取token
    
    try:
        async with websockets.connect(uri) as websocket:
            print("WebSocket连接成功")
            
            # 发送测试消息
            test_message = {
                "sessionId": "test-session-001",
                "content": "你好"
            }
            
            await websocket.send(json.dumps(test_message))
            print(f"发送消息: {test_message}")
            
            # 接收响应
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                    print(f"收到响应: {response}")
                    
                    # 解析JSON响应
                    try:
                        data = json.loads(response)
                        if data.get("role") == "end":
                            print("对话结束")
                            break
                    except json.JSONDecodeError:
                        print(f"无法解析JSON: {response}")
                        
                except asyncio.TimeoutError:
                    print("等待响应超时")
                    break
                    
    except Exception as e:
        print(f"连接错误: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())