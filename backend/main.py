from fastapi import FastAPI;
# 注文照会の依存を追加
import logging
import sqlite3
import asyncio
from fastapi import HTTPException
from langgraph.errors import GraphRecursionError
from google.genai.errors import APIError
from langchain_google_genai.chat_models import GoogleRateLimitError

# ローカルとVercelの起動方法に対応
if __package__:
    from .services.order_service import find_order
    from .agent import ask_agent
    from .config import ConfigurationError
    from .schemas import ChatRequest, ChatResponse
else:
    from services.order_service import find_order
    from agent import ask_agent
    from config import ConfigurationError
    from schemas import ChatRequest, ChatResponse

app = FastAPI (
    title = "Smart Ops Agent API",
    description = "Smart Ops Agent Backend",
    version = "0.1.0",
)

@app.get("/api/health")
def health_check() -> dict[str,str]:
    return {
        "status": "OK",
        "service": "smart-ops-agent",
    }


# 注文照会API
@app.get("/api/orders/{order_id}")
def get_order(order_id: str) -> dict:
    try:
        order = find_order(order_id)

    except ValueError as error:
        raise HTTPException(
            status_code=422, detail=str(error)
        ) from error
    
    except sqlite3.Error as error:
        logging.getLogger(__name__).exception("注文データベースの照会に失敗しました。")
        raise HTTPException(
            status_code=503, detail="注文データを取得できません。時間をおいて再試行してください。"
        ) from error
    
    if order is None:
        raise HTTPException(status_code=404, detail="該当する注文が見つかりません。")
    return {"order": order, "data_source": "demo"}

# エージェント会話
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        return await ask_agent(request)
    except ConfigurationError as error:
        raise HTTPException(
            status_code=503,
            detail="AI機能の設定が不足しています。管理者にお問い合わせください。",
        ) from error
    except (asyncio.TimeoutError, GraphRecursionError) as error:
        raise HTTPException(
            status_code=504,
            detail="処理時間または処理回数の上限に達しました。質問を短くして再度お試しください。",
        ) from error
    # 利用制限を明示する
    except GoogleRateLimitError as error:
        logging.getLogger(__name__).warning(
            "Gemini APIのリクエストが利用制限により拒否されました。"
        )
        raise HTTPException(
            status_code=429,
            detail=(
                "Gemini APIの利用制限に達しました。"
                "利用枠の回復を待ってから再度お試しください。解消しない場合は管理者にお問い合わせください。"
            ),
        ) from error
    except APIError as error:
        logging.getLogger(__name__).exception("モデルAPIの呼び出しに失敗しました。")
        raise HTTPException(
            status_code=502,
            detail="AIサービスに接続できませんでした。しばらくしてから再度お試しください。解消しない場合は管理者にお問い合わせください。",
        ) from error
    except Exception as error:
        logging.getLogger(__name__).exception("Agentの実行に失敗しました。")
        raise HTTPException(
            status_code=500,
            detail="回答を生成できませんでした。再試行してください。",
        ) from error
