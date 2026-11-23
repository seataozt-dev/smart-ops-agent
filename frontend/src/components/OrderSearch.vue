<script setup>
import { ref } from 'vue'

// 検索フォームの状態
const orderId = ref('ORD-001')
const loading = ref(false)
const order = ref(null)
const errorMessage = ref('')
const fields = [
  ['order_id', '注文番号'], ['customer_name', '顧客'], ['product_name', '商品'],
  ['quantity', '注文数量'], ['available_stock', '利用可能在庫'],
  ['warehouse_name', '倉庫'], ['scheduled_ship_date', '出荷予定日'],
]

async function searchOrder() {
  if (loading.value) return
  order.value = null
  errorMessage.value = ''
  const normalized = orderId.value.trim().toUpperCase()
  if (!/^ORD-\d{3}$/.test(normalized)) {
    errorMessage.value = '注文番号は ORD-001 の形式で入力してください。'
    return
  }
  orderId.value = normalized
  loading.value = true
  try {
    const response = await fetch(
      `/api/orders/${encodeURIComponent(normalized)}`, {
      signal: AbortSignal.timeout(10000),
    }
    )
    if (!response.ok) {
      const messages = {
        404: '該当する注文が見つかりません。', 422: '注文番号の形式を確認してください。'
      }
      throw new Error(
        messages[response.status] || '注文データを取得できません。時間をおいて再試行してください。'
      )
    }
    const data = await response.json()
    order.value = data.order
  } catch (error) {
    // 前回の結果を消し、失敗を明示する
    errorMessage.value = error instanceof TypeError || error?.name === 'TimeoutError'
      ? '通信に失敗したか、応答の待機時間を超えました。通信環境を確認し、再度お試しください。'
      : error instanceof SyntaxError
        ? 'サーバーの応答を読み取れませんでした。しばらくしてから再度お試しください。'
        : error.message || '検索に失敗しました。再度お試しください。'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section id="order-search" class="section container" aria-labelledby="order-search-title">
    <div class="section-heading">
      <h2 id="order-search-title">
        注文検索
      </h2>
      <span class="status done">
        注文番号検索
      </span>
    </div>
    <p>テストデータを検索します。ORD-001 ～ ORD-004 をお試しください。</p>
    <form class="order-form" @submit.prevent="searchOrder" :aria-busy="loading">
      <label for="order-id">注文番号</label>
      <div class="order-input-row">
        <input id="order-id" v-model="orderId" :disabled="loading" maxlength="32" placeholder="ORD-001"
          autocomplete="off" aria-describedby="order-hint" required>
        <button class="button" type="submit" :disabled="loading">
          {{ loading ? '検索中…' : '注文を検索' }}
        </button>
      </div>
    </form>
    <p v-if="loading" role="status">
      注文データを取得しています。
    </p>
    <p v-if="errorMessage" class="order-error" role="alert">{{ errorMessage }}</p>
    <div v-if="order" class="order-result" aria-live="polite">
      <h3>{{ order.order_id }} の検索結果</h3>
      <dl>
        <div v-for="[key, label] in fields" :key="key">
          <dt>{{ label }}</dt>
          <dd>{{ order[key] }}</dd>
        </div>
        <div>
          <dt>出荷状態</dt>
          <dd>{{ order.status === 'shipped' ? '出荷済み' : '未出荷' }}</dd>
        </div>
      </dl>
      <p class="section-note">
        サンプルデータを使用しています。<br>
        異常判定・AIによる分析は、次のAIエージェントから確認してください。
      </p>
    </div>
    <p v-else-if="!loading && !errorMessage" class="section-note">
      注文番号を入力して検索すると、詳細がここに表示されます。
    </p>
  </section>
</template>
