<script setup>
import { ref } from 'vue'
// 回答表示コンポーネント
import MarkdownAnswer from './MarkdownAnswer.vue'

// デモ用の質問例
const sampleQuestions = [
  {
    label: '注文確認',
    text: 'ORD-001 の注文状況を教えて。',
  },
  {
    label: '異常・対応案',
    text: '2026-11-21を基準に、ORD-003の異常と、規定に沿った対応案を教えて。',
  },
  {
    label: '業務ルール検索',
    text: '在庫不足の場合、どう対応しますか？',
  },
]

// 入力欄への設定だけを行う
function selectSample(text) {
  if (loading.value) return
  question.value = text
  document.getElementById('agent-question')?.focus()
}

// この画面だけの会話状態
const question = ref('ORD-003 の注文状況を教えて。')
const previousOrderId = ref(null)
const messages = ref([])
const loading = ref(false)
const errorMessage = ref('')

const statusLabels = {
  found: '取得成功',
  not_found: '該当なし',
  invalid_input: '入力エラー',
  unavailable: '取得失敗',
  // 文書検索の状態
  retrieved: '候補文書を取得',
}

async function sendMessage() {
  const text = question.value.trim()
  if (!text || loading.value) return

  errorMessage.value = ''
  loading.value = true

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        message: text,
        previous_order_id: previousOrderId.value,
      }),
      signal: AbortSignal.timeout(200000),
    })

    if (!response.ok) {
      const data = await response.json().catch(() => ({}))
      const detail =
        typeof data.detail === 'string'
          ? data.detail
          : response.status === 422
            ? '入力内容を確認してください。質問は1,000文字以内、注文番号は ORD-001 の形式で指定してください。'
            : `回答を取得できませんでした（HTTP ${response.status}）。しばらくしてから再度お試しください。`
      throw new Error(detail)
    }

    const data = await response.json()

    messages.value.push({
      question: text,
      answer: data.answer,
      tools: data.tool_calls,
    })

    // 表示履歴制限
    messages.value = messages.value.slice(-6)
    previousOrderId.value = data.previous_order_id
    question.value = ''
  } catch (error) {
    errorMessage.value =
      error?.name === 'TimeoutError'
        ? '回答の取得に時間がかかっています。しばらくしてから再度お試しください。'
        : error instanceof TypeError
          ? 'サーバーに接続できません。通信環境を確認し、しばらくしてから再度お試しください。'
          : error instanceof SyntaxError
            ? 'サーバーの応答を読み取れませんでした。しばらくしてから再度お試しください。'
            : error.message || '質問を送信できませんでした。再度お試しください。'
  } finally {
    loading.value = false
  }
}

function resetConversation() {
  messages.value = []
  previousOrderId.value = null
  errorMessage.value = ''
  question.value = ''
}
</script>

<template>
  <section id="agent-chat" class="section
    container" aria-labelledby="agent-title">
    <div class="section-heading">
      <h2 id="agent-title">注文確認と対応サポート</h2>
      <span class="status = done">AI Agent ー 注文照会・異常分析・規定検索</span>
    </div>

    <p>
      ORD-001 ～ ORD-004 の注文照会、出荷遅延、在庫不足など分析ができます。<br>
      問題発生したとき、業務手順書から対応ルールも検索できます。<br>
      分析の既定基準日は 2026-11-21 です。
    </p>

    <p class="section-note">
      参照中の注文：{{ previousOrderId || 'なし' }}
    </p>

    <!-- 前提示す-->
    <p class="section-note">
      回答は対応検討の参考情報です。注文変更や通知は実行しません。
    </p>

    <!-- 質問例選択-->
    <div class="sample-questions" role="group" aria-label="質問例">
      <button v-for="sample in sampleQuestions" :key="sample.label" type="button" :disabled="loading"
        @click="selectSample(sample.text)">
        {{ sample.label }}
      </button>
    </div>

    <div class="agent-history">
      <article v-for="(message, index) in messages" :key="index" class="agent-turn">
        <h3>ユーザー：</h3>
        <p class="agent-text">{{ message.question }}</p>

        <h3>エージェント：</h3>
        <MarkdownAnswer :content="message.answer" />

        <details v-if="message.tools.length" class="agent-records">
          <summary>ツール実行記録（{{ message.tools.length }}件）</summary>
          <ul>
            <li v-for="(tool, toolIndex) in message.tools" :key="toolIndex">
              {{ tool.name }} /

              <span v-if="tool.order_id">{{ tool.order_id }} /</span>
              {{ statusLabels[tool.status] || tool.status }}

              <div v-if="tool.sources?.length">
                <p class="section-note">
                  検索候補です。回答で実際に引用した規定は本文のIDで確認してください。
                </p>

                <details v-for="source in tool.sources" :key="source.id">
                  <summary>
                    {{ source.id }} / {{ source.section }} / {{ source.source }}
                  </summary>
                  <p class="agent-text">{{ source.text }}</p>
                </details>
              </div>
            </li>
          </ul>
        </details>
        <p v-else class="section-note">この回答ではツールを実行していません。</p>
      </article>
    </div>

    <form class="agent-form" :aria-busy="loading" @submit.prevent="sendMessage">
      <label for="agent-question">質問</label>
      <textarea id="agent-question" v-model="question" rows="3" maxlength="1000" required :disabled="loading"
        placeholder="ORD-003 の在庫数を教えて。"></textarea>

      <div class="agent-actions">
        <button class="button" type="submit" :disabled="loading || !question.trim()">
          {{ loading ? '確認中…' : 'Agentに質問する' }}
        </button>
        <button class="agent-reset" type="button" :disabled="loading" @click="resetConversation">
          会話をクリア
        </button>
      </div>
    </form>

    <p v-if="loading" role="status">質問に応じて情報を確認し、回答を作成しています。</p>
    <p v-if="errorMessage" class="order-error" role="alert">{{ errorMessage }}</p>
  </section>
</template>

<style scoped>
/* Agent画面のスタイル*/
.agent-form {
  max-width: 760px;
  margin-top: var(--space-lg);
}

.agent-form label {
  display: block;
  font-weight: 600;
  margin-bottom: var(--space-xs);
}

textarea {
  width: 100%;
  box-sizing: border-box;
  padding: var(--space-md);
  resize: vertical;
  border: 1px solid var(--color-muted);
  border-radius: 2px;
  background: var(--color-paper-3);
  color: var(--color-ink);
  font: inherit;
}

.agent-actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-md);
  margin-top: var(--space-md);
}

.agent-reset {
  min-height: 48px;
  padding: var(--space-sm) var(--space-lg);
  border: 1px solid var(--color-rule);
  background: var(--color-paper);
  color: var(--color-ink);
  cursor: pointer;
}

.agent-reset:hover {
  background: var(--color-paper-2);
}

button:disabled,
textarea:disabled {
  background: var(--color-paper-2);
  color: var(--color-muted);
  border-color: var(--color-rule);
  cursor: not-allowed;
}

.agent-turn {
  border-top: 1px solid var(--color-rule);
  padding-block: var(--space-lg);
}

.agent-turn h3 {
  font-size: 18px;
  margin-bottom: var(--space-xs);
}

.agent-text {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  margin-bottom: var(--space-lg);
}

.agent-records summary {
  cursor: pointer;
  min-height: 44px;
  display: flex;
  align-items: center;
}

.agent-records li {
  overflow-wrap: anywhere;
}

/* 質問例ボタン*/
.sample-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-block: var(--space-lg);
}

.sample-questions button {
  min-height: 44px;
  padding: 10px 16px;
  border: 1px solid var(--color-rule);
  border-radius: 6px;
  background: var(--color-paper);
  color: var(--color-ink);
  font: inherit;
  cursor: pointer;
}

.sample-questions button:hover:not(:disabled) {
  background: var(--color-paper-2);
}

.sample-questions button:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: 3px;
}

.sample-questions button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
