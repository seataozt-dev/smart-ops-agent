<script setup>
import { ref } from 'vue'

// 接続確認の状態を管理する
const loading = ref(false)
const result = ref(null)
const errorMessage = ref('')

// バックエンドのヘルスチェックを実行する
async function checkHealth() {
  loading.value = true
  result.value = null
  errorMessage.value = ''

  try {
    const response = await fetch('/api/health', {
      signal: AbortSignal.timeout(10000),
    })

    // HTTPエラーを検出する
    if (!response.ok) {
      throw new Error(`サーバーから正常な応答を取得できませんでした（HTTP ${response.status}）。`)
    }

    result.value = await response.json()
  } catch (error) {
    // 通信失敗の理由を表示する
    errorMessage.value =
      error?.name === 'TimeoutError'
        ? '応答の待機時間を超えました。しばらくしてから再度お試しください。'
        : error instanceof TypeError
          ? 'サーバーに接続できません。通信環境を確認してください。'
          : error instanceof SyntaxError
            ? 'サーバーの応答を読み取れませんでした。しばらくしてから再度お試しください。'
            : error.message || '接続を確認できませんでした。再度お試しください。'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section>
    <h2>バックエンド接続確認</h2>

    <button :disabled="loading" @click="checkHealth">
      {{ loading ? '確認中…' : '接続を確認' }}
    </button>

    <div v-if="result" role="status">
      <p>ステータス：{{ result.status }}</p>
      <p>サービス：{{ result.service }}</p>
    </div>

    <p v-if="errorMessage" role="alert">
      接続に失敗しました：{{ errorMessage }}
    </p>
  </section>
</template>
