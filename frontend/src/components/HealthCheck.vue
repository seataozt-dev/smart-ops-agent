<script setup>
import { ref } from 'vue'

// 接続確認の状態を管理する / 管理连接检查状态
const loading = ref(false)
const result = ref(null)
const errorMessage = ref('')

// バックエンドのヘルスチェックを実行する / 执行后端健康检查
async function checkHealth() {
  loading.value = true
  result.value = null
  errorMessage.value = ''

  try {
    const response = await fetch('/api/health', {
      signal: AbortSignal.timeout(10000),
    })

    // HTTPエラーを検出する / 检测 HTTP 错误
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`)
    }

    result.value = await response.json()
  } catch (error) {
    // 通信失敗の理由を表示する / 显示通信失败原因
    errorMessage.value =
      error instanceof Error ? error.message : '接続エラー / 连接错误'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section>
    <h2>バックエンド接続確認 / 后端连接检查</h2>

    <button :disabled="loading" @click="checkHealth">
      {{ loading ? '確認中… / 检查中…' : '接続を確認 / 检查连接' }}
    </button>

    <div v-if="result" role="status">
      <p>ステータス / 状态：{{ result.status }}</p>
      <p>サービス / 服务：{{ result.service }}</p>
    </div>

    <p v-if="errorMessage" role="alert">
      接続に失敗しました / 连接失败：{{ errorMessage }}
    </p>
  </section>
</template>