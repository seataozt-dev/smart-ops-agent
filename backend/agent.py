"""Agentの組み立てと実行"""

import asyncio
import json
from functools import lru_cache

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI

if __package__:
    from .config import get_model_settings
    from .schemas import ChatRequest, ChatResponse, ToolRecord
    # RAG対応の指示へ変更
    from .prompts import RAG_SYSTEM_PROMPT as SYSTEM_PROMPT
    # RAGツールを追加
    from .tools.rag_tool import search_business_rules

    from .tools.analysis_tool import analyze_order
    from .tools.db_tool import get_order
    from .agent_logging import trace_agent
else:
    from config import get_model_settings
    from schemas import ChatRequest, ChatResponse, ToolRecord
    # RAG対応の指示へ変更
    from prompts import RAG_SYSTEM_PROMPT as SYSTEM_PROMPT
    # RAGツールを追加
    from tools.rag_tool import search_business_rules

    from tools.analysis_tool import analyze_order
    from tools.db_tool import get_order
    from agent_logging import trace_agent


@lru_cache(maxsize=1)
def get_agent():
    # モデル設定だけを共有し、会話状態は共有しない
    api_key, model_name = get_model_settings()

    model = ChatGoogleGenerativeAI(
        model=model_name,
        api_key=api_key,
        vertexai=False,
        timeout=180,
        max_retries=0,
    )

    return create_agent(
        model=model,
        # 分析ツールを登録
        # 規定検索ツールを登録
        tools=[get_order, analyze_order, search_business_rules],
        system_prompt=SYSTEM_PROMPT,
    )

# 実行ログを付与
@trace_agent
async def ask_agent(request: ChatRequest) -> ChatResponse:
    agent = get_agent()

    # 直前の注文番号だけを参照情報として渡す
    context = request.previous_order_id or "なし"
    user_message = (
        f"直前の注文番号： {context}\n"
        f"今回の質問：\n{request.message}"
    )

    # 実行時間と処理ステップ数を制限する
    result = await asyncio.wait_for(
        agent.ainvoke(
            {"messages": [{"role": "user", "content": user_message}]},
            config={"recursion_limit": 8},
        ),
        timeout=200,
    )

    records = []
    previous_order_id = request.previous_order_id

    # 実際のツール応答から記録を作る
    for message in result["messages"]:
        if not isinstance(message, ToolMessage):
            continue
        # 両方のツールを記録
        if message.name not in {"get_order", "analyze_order", "search_business_rules",}:
            continue

        # 規定検索を個別に記録
        if message.name == "search_business_rules":
            payload = json.loads(message.content)

            records.append(
                ToolRecord(
                    name=message.name,
                    status=payload["status"],
                    sources=payload.get("sources", []),
                )
            )

            # 注文の参照状態を変更しない
            continue

        payload = json.loads(message.content)
        records.append(
            ToolRecord(
                # 実際のツール名を使う
                name=message.name,
                order_id=payload["order_id"],
                status=payload["status"],
            )
        )

        # 未発見時に古い注文を参照し続けない
        previous_order_id = (
            payload["order_id"]
            if payload["status"] == "found"
            else None
        )

    final_message = result["messages"][-1]
    if not isinstance(final_message, AIMessage):
        raise RuntimeError("Agentから回答を取得できませんでした。")

    content = final_message.content
    if isinstance(content, str):
        answer = content
    else:
        answer = "\n".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    if not answer.strip():
        raise RuntimeError("Agentの回答が空でした。")

    return ChatResponse(
        answer=answer,
        previous_order_id=previous_order_id,
        tool_calls=records,
    )
