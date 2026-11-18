<!-- Codex 改修 / Codex 修改 -->
<!-- <script setup></script> -->
<script setup>
import HealthCheck from './components/HealthCheck.vue'
</script>

<template>
  <h1>You did it!</h1>
  <p>
    Visit <a href="https://vuejs.org/" target="_blank" rel="noopener">vuejs.org</a> to read the
    documentation
  </p>

  <!-- Codex 改修：接続確認コンポーネントを追加 / Codex 修改：添加连接检查组件 -->
  <HealthCheck />
</template>

<style scoped></style>
