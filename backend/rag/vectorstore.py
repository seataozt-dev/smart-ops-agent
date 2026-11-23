"""小規模な文書ベクトル検索"""

import hashlib
import json
import math
import re
from pathlib import Path

from google import genai
from google.genai import types

if __package__ == "backend.rag":
    from ..config import get_model_settings
else:
    from config import get_model_settings

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
MANUAL_PATH = DATA_DIR / "manual.md"
INDEX_PATH = DATA_DIR / "manual_index.json"

# embeddingモデル
EMBEDDING_MODEL = "gemini-embedding-001"
DIMENSIONS = 768

# 文書の分割とベクトル化を実行し、
# 本文・出典・ベクトル・文書のハッシュ値などを manual_index.json に保存します。
# 既存の索引がある場合は上書きせず、エラーにします。
def build_index() -> int:
    # 既存索引を誤って上書きしない
    if INDEX_PATH.exists():
        raise FileExistsError(
            "manual_index.jsonは既に存在します。既存の索引を別名で保存してから再実行してください。"
        )

    chunks = load_chunks()
    vectors = embed(
        [f"{item['section']}\n{item['text']}" for item in chunks],
        "RETRIEVAL_DOCUMENT",
    )

    payload = {
        "model": EMBEDDING_MODEL,
        "dimensions": DIMENSIONS,
        "document_hash": document_hash(MANUAL_PATH),
        "chunks": [
            {**chunk, "vector": vector}
            for chunk, vector in zip(chunks, vectors, strict=True)
        ],
    }

    # 排他
    with INDEX_PATH.open("x", encoding="utf-8") as output:
        json.dump(payload, output, ensure_ascii=False)

    return len(chunks)

# 業務手順書を読み込み、見出し（##）ごとに分割します。
# 規定ID・本文・IDの重複を検証し、出典や見出しを含む文書片の一覧を返します。
def load_chunks(path: Path = MANUAL_PATH) -> list[dict]:
    # 第2レベル 分割
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"^## ", text, flags=re.MULTILINE)[1:]
    chunks = []

    for section in sections:
        heading, _, body = section.partition("\n")
        rule_id, _, title = heading.strip().partition(" ")

        if not re.fullmatch(r"RULE-[0-9]{3}", rule_id):
            raise ValueError(f"規定の見出し形式が正しくありません：{heading}")

        if not body.strip():
            raise ValueError(f"規定の本文が空です：{rule_id}")

        chunks.append({
            "id": rule_id,
            "source": path.name,
            "section": title.strip(),
            "text": body.strip(),
        })

    if not chunks:
        raise ValueError("業務手順書に規定の見出しが見つかりません。")

    if len({chunk["id"] for chunk in chunks}) != len(chunks):
        raise ValueError("規定IDが重複しています。")

    return chunks

# Google の埋め込みモデルを呼び出し、テキストを768次元のベクトルに変換します。
# 取得したベクトルを正規化して返します。
def embed(texts: list[str], task_type: str) -> list[list[float]]:
    api_key, _ = get_model_settings()

    # APIキーは保存せず、その場で使用
    with genai.Client(
        api_key=api_key,
        vertexai=False,
        http_options=types.HttpOptions(timeout=20000),
    ) as client:
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=DIMENSIONS,
            ),
        )

    embeddings = response.embeddings or []

    if len(embeddings) != len(texts):
        raise ValueError("取得した埋め込みベクトルの件数が入力件数と一致しません。")

    return [normalize(item.values or []) for item in embeddings]

# ベクトルの次元数や数値の妥当性を検証し、長さが1になるように正規化します。
# 類似度計算に使用します。
def normalize(values: list[float]) -> list[float]:
    # ベクトルを正規化
    if len(values) != DIMENSIONS:
        raise ValueError("埋め込みベクトルの次元数が設定と一致しません。")

    if not all(math.isfinite(value) for value in values):
        raise ValueError("埋め込みベクトルに不正な数値が含まれています。")

    length = math.sqrt(sum(value * value for value in values))
    if length == 0:
        raise ValueError("埋め込みベクトルの長さが0のため、正規化できません。")

    return [value / length for value in values]


# 文書ファイルの SHA-256 ハッシュ値を計算します。
# 索引作成後に文書が変更されていないかを確認するために使用します。
def document_hash(path: Path) -> str:
    # return hashlib.sha256(path.read_bytes()).hexdigest()
    text = path.read_text(encoding="utf-8")
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


# 保存済みの索引と現在の文書・設定が一致するかを確認します。
# 検索文をベクトル化して各文書片との類似度を計算し、上位の規定を本文・出典・スコア付きで返します。
# 既定の取得件数は3件です。
def search_rules(query: str, top_k: int = 3) -> list[dict]:
    query = query.strip()
    if not query or len(query) > 1000:
        raise ValueError("検索語は1文字以上1,000文字以内で入力してください。")

    index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))

    # 文書変更時再構築
    if (
        index["model"] != EMBEDDING_MODEL
        or index["dimensions"] != DIMENSIONS
        or index["document_hash"] != document_hash(MANUAL_PATH)
    ):
        raise ValueError("検索索引が現在の文書または設定と一致しません。索引を再作成してください。")

    query_vector = embed([query], "RETRIEVAL_QUERY")[0]
    candidates = []

    for chunk in index["chunks"]:
        document_vector = normalize(chunk["vector"])
        score = sum(
            left * right
            for left, right in zip(
                query_vector,
                document_vector,
                strict=True,
            )
        )

        candidates.append({
            "id": chunk["id"],
            "source": chunk["source"],
            "section": chunk["section"],
            "text": chunk["text"],
            "score": round(score, 4),
        })

    candidates.sort(key=lambda item: item["score"], reverse=True)
    return candidates[:top_k]