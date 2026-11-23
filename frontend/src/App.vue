<!-- <script setup></script> -->
<script setup>
// ホーム
import HomePage from './components/HomePage.vue'
// 注文照会
import OrderSearch from './components/OrderSearch.vue'
// Agent対話
import AgentChat from './components/AgentChat.vue'
// バックエンド接続確認
import HealthCheck from './components/HealthCheck.vue'
import './styles/home.css'
</script>

<template>
  <HomePage>
    <template #orders>
      <OrderSearch />
      <AgentChat />
    </template>

    <template #apicheck>
      <HealthCheck />
    </template>
  </HomePage>
</template>

<style scoped></style>
