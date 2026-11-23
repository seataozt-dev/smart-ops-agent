"""業務手順書の索引を作成"""

from ..rag.vectorstore import build_index


if __name__ == "__main__":
    count = build_index()
    print(f"検索索引を作成しました。規定数：{count}件")
