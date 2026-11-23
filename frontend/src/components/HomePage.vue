<script setup>
// 表示内容は実装状況と分けて管理する
const features = [
  { name: '注文照会', en: 'Order lookup', text: '注文番号から、顧客・商品・在庫・出荷予定を確認。', example: '「ORD-001 の状況を教えて」', method: '入力条件を検証し、固定のクエリで注文データを取得します。', tech: 'Python / SQLite' },
  { name: '異常分析', en: 'Exception analysis', text: '指定した注文の出荷遅延と在庫不足を検出。', example: '「2026-11-21を基準に、ORD-003の異常を教えて」', method: '基準日・出荷状態・在庫数を使い、Pythonで遅延と不足数量を計算します。', tech: 'Python / 業務ロジック' },
  { name: 'ルール検索', en: 'Knowledge retrieval', text: '業務手順書から、判断の根拠となる規定を検索。', example: '「在庫不足の対応ルールは？」', method: '文書を分割・索引化し、質問に関連する文章と出典を取得します。', tech: 'RAG / 文書インデックス' },
  { name: '対応提案', en: 'Action guidance', text: '注文の事実と規定を合わせて、次の対応を提案。', example: '「この注文の対応案をまとめて」', method: 'ツールの結果をLLMが整理。事実・根拠・提案を区別して回答します。', tech: 'LLM / Agent' },
]
const technologies = [
  ['画面', 'Vue 3 + Vite', '対話と結果を表示するフロントエンド', '導入済み'],
  ['API', 'Python + FastAPI', '画面と業務処理をつなぐAPI', '導入済み'],
  ['公開', 'GitHub + Vercel', 'ソース管理とWebアプリのデプロイ', '導入済み'],
  ['AI', 'Gemini + LangChain', '質問に応じたツール選択と回答・対応案の生成', '導入済み'],
  // 導入状態を更新
  ['データ', 'SQLite', '読み取り専用の模擬注文データ', '導入済み'],
  ['検索', 'RAG / Gemini Embedding', '文書をベクトル検索し、候補と規定IDを表示', '導入済み'],
]
</script>

<template>

  <header class="site-header">
    <div class="container header-inner">
      <a class="wordmark" href="#main" aria-label="Smart Ops Agent ホーム">
        <span class="brand-mark" aria-hidden="true">CHO</span>Smart Ops Agent
      </a>
      <nav aria-label="メインナビゲーション">
        <a href="#features">機能</a>
        <a href="#flow">処理フロー</a>
        <a href="#technology">技術構成</a>
      </nav>
      <a class="nav-demo" href="#agent-chat">Agentを試す</a>
    </div>
  </header>

  <main id="main">
    <section class="hero container" aria-labelledby="hero-title">
      <h1 id="hero-title">物流業務AIアシスタント<br></h1>
      <div class="hero-bottom">
        <p class="lead">注文・在庫・業務ルールをつなぐ、業務支援AIエージェント</p>
        <div class="actions"><a class="button" href="#flow">仕組みを見る</a>
          <!-- 
          <a class="text-link" href="https://github.com/seataozt-dev/smart-ops-agent" target="_blank"
            rel="noopener noreferrer">
            GitHubでコードを見る
          </a>
          -->
        </div>
      </div>
    </section>

    <!-- 検索機能-->
    <slot name="orders" />

    <!-- 画面説明-->
    <section id="features" class="section container" aria-labelledby="features-title">
      <div class="section-heading">
        <h2 id="features-title">機能一覧</h2>
        <p class="status done">機能説明</p>
      </div>
      <div class="feature-list">
        <details v-for="(feature, index) in features" :key="feature.name" class="feature">
          <summary>
            <span class="feature-index">{{ String(index + 1).padStart(2, '0') }}</span>
            <span class="feature-name">
              <strong>{{ feature.name }}</strong>
              <small>{{ feature.en }}</small>
            </span>
            <span class="feature-description">{{ feature.text }}</span>
            <span class="expand" aria-hidden="true">＋</span>
          </summary>
          <div class="feature-detail">
            <p>{{ feature.example }}</p>
            <p>{{ feature.method }}</p>
            <span class="technical-note">{{ feature.tech }}</span>
          </div>
        </details>
      </div>
      <!-- 説明補足の追加-->
      <p class="section-note">
        各項目を開くと実装方法を確認できます。<br>
        模擬注文の照会・異常分析・業務ルール検索・対応案の生成を体験できます。
      </p>
    </section>

    <!-- 機能実現のフローチャート-->
    <section id="flow" class="flow-section" aria-labelledby="flow-title">
      <div class="container">
        <div class="section-heading">
          <h2 id="flow-title">質問から回答までのフローチャート</h2>
        </div>
        <p class="flow-intro">必要なツールを選び、取得した事実をもとに回答します。</p>
        <figure class="flowchart" aria-label="ユーザーの質問からAgentがツールを選択。注文照会、異常分析、ルール検索の結果を整理し、対応案と根拠を表示します。">
          <div class="flow-node question">ユーザーの質問
            <span>自然言語で依頼</span>
          </div>
          <div class="connector" aria-hidden="true">↓</div>
          <div class="flow-node agent-node">Agent
            <span>意図を理解し、ツールを選択</span>
          </div>
          <div class="connector" aria-hidden="true">↓</div>
          <div class="tool-branches">
            <div class="tool-node">
              <strong>注文照会</strong>
              <span>注文データを取得</span>
            </div>
            <div class="tool-node">
              <strong>異常分析</strong>
              <span>遅延・不足を計算</span>
            </div>
            <div class="tool-node">
              <strong>ルール検索</strong>
              <span>RAGで規定を参照</span>
            </div>
          </div>
          <div class="connector" aria-hidden="true">↓</div>
          <div class="flow-node agent-node">Agent
            <span>結果を整理し、回答・対応案を生成</span>
          </div>
          <div class="connector" aria-hidden="true">↓</div>
          <div class="flow-node answer">回答を表示
            <span>注文の事実 / ルールの出典 / ツール実行記録</span>
          </div>
          <figcaption>
            ツールは必要に応じて呼び出します。すべてを毎回実行する設計ではありません。
          </figcaption>
        </figure>
      </div>
    </section>

    <section id="technology" class="section container" aria-labelledby="tech-title">
      <div class="section-heading">
        <h2 id="tech-title">技術構成</h2>
        <p>画面・業務ロジック・AIを分離して開発した。</p>
      </div>
      <div class="tech-table" role="table" aria-label="技術構成と導入状況">
        <div v-for="row in technologies" :key="row[0]" class="tech-row" role="row">
          <span role="cell" class="tech-role">{{ row[0] }}</span>
          <strong role="cell">{{ row[1] }}</strong>
          <span role="cell" class="tech-description">{{ row[2] }}</span>
        </div>
      </div>
      <div class="principle" display: block>

        <p>役割分担<br>
          <strong>
            　計算　　　　→　プログラム<br>
            　理解・説明　→　LLM
          </strong>
        </p>
        <span>情報がない場合は「不明」と返します。<br>事実と提案を混同しない設計を目指します。</span>
      </div>
    </section>

    <!-- API接続の確認-->
    <section id="demo" class="demo-section" aria-labelledby="demo-title">
      <div class="container demo-layout">
        <div>
          <h2 id="demo-title">API接続の確認</h2>
          <p>VueからFastAPIにリクエストします。</p>
          <p class="section-note">
            このチェックはAPIの疎通確認です。
            AIモデルと文書検索の動作は「Agentを試す」から確認できます。
          </p>
        </div>
        <div class="health-panel">
          <slot name="apicheck" />
        </div>
      </div>
    </section>

    <section id="roadmap" class="section container roadmap" aria-labelledby="roadmap-title">
      <div>
        <h2 id="roadmap-title">今後の拡張</h2>
        <p>本期スコープには含まれていません。</p>
      </div>
      <ul>
        <li>
          確認後のタスク作成<span>今後検討</span>
        </li>
        <li>
          ログイン・権限管理<span>今後検討</span></li>
        <li>
          文書アップロード・知識庫管理<span>今後検討</span>
        </li>
        <li>
          メール通知<span>今後検討</span>
        </li>
      </ul>
    </section>
  </main>
  <footer class="site-footer container">
    <a class="wordmark" href="#main">Smart Ops Agent</a>
    <p>物流業務支援 / 個人開発ポートフォリオ</p>
    <!-- 
    <a href="https://github.com/seataozt-dev/smart-ops-agent" target="_blank" rel="noopener noreferrer">
      GitHub
    </a>
    -->
  </footer>
</template>
