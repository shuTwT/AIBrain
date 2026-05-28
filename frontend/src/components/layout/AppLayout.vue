<script setup lang="ts">
import Sidebar from './Sidebar.vue'
import Header from './Header.vue'
</script>

<template>
  <div class="app-layout">
    <Sidebar />
    <main class="main-content">
      <Header />
      <div class="content-area">
        <slot />
      </div>
    </main>
  </div>
</template>

<style scoped>
.app-layout {
  min-height: 100vh;
  background: #0F172A;
}

.main-content {
  margin-left: 240px;
  min-height: 100vh;
}

.content-area {
  padding: 0 32px 32px;
}
</style>