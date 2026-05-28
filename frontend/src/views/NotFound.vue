<script setup lang="ts">
</script>

<template>
  <div class="not-found">
    <h1 class="code">404</h1>
    <p class="message">页面不存在</p>
    <RouterLink to="/" class="home-link">返回首页</RouterLink>
  </div>
</template>

<style scoped>
.not-found {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  background: #0F172A;
}

.code {
  font-size: 120px;
  font-weight: 700;
  color: #22C55E;
}

.message {
  font-size: 24px;
  color: #F8FAFC;
}

.home-link {
  font-size: 14px;
  color: #22C55E;
  text-decoration: none;
}

.home-link:hover {
  text-decoration: underline;
}
</style>