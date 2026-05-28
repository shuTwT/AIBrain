<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { Bell, User } from 'lucide-vue-next'

const route = useRoute()
const authStore = useAuthStore()

const pageTitle = computed(() => route.meta.title || 'RAG 知识库')
const userName = computed(() => authStore.user?.displayName || authStore.user?.username || '用户')
</script>

<template>
  <header class="header">
    <div class="header-left">
      <h1 class="page-title">{{ pageTitle }}</h1>
    </div>

    <div class="header-right">
      <button class="header-btn notification-btn">
        <Bell :size="20" />
      </button>

      <div class="user-info">
        <User :size="20" class="user-icon" />
        <span class="user-name">{{ userName }}</span>
      </div>
    </div>
  </header>
</template>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 32px;
  margin-bottom: 32px;
}

.header-left {
  flex: 1;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #F8FAFC;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-btn {
  padding: 8px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #64748B;
  cursor: pointer;
  transition: all 150ms ease;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-btn:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #F8FAFC;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
}

.user-icon {
  color: #64748B;
}

.user-name {
  font-size: 14px;
  color: #F8FAFC;
}
</style>