# 连接第三方mcp工具
from langchain_mcp_adapters.client import MultiServerMCPClient # type: ignore
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

client = MultiServerMCPClient(
    {
        # 联网搜索
        "WebSearch": {
            "url": "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/sse",
            "headers": {"Authorization": f"Bearer {API_KEY}"},
            "transport": "sse",
        },
        # 高德地图
        "AmapMaps": {
            "url": "https://dashscope.aliyuncs.com/api/v1/mcps/amap-maps/sse",
            "headers": {"Authorization": f"Bearer {API_KEY}"},
            "transport": "sse",
        },
        # 12306火车票查询
        # "ChinaRailway": {
        #     "url": "https://dashscope.aliyuncs.com/api/v1/mcps/china-railway/sse",
        #     "headers": {"Authorization": f"Bearer {API_KEY}"},
        #     "transport": "sse",
        # },
        # 本地服务
        # "weather": {
        #     "url": "http://localhost:8000/sse",
        #     "transport": "sse",
        # },
    }
)
