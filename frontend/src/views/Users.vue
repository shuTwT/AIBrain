<script setup lang="ts">
import AppLayout from '@/components/layout/AppLayout.vue'
import { Users as UsersIcon, UserCheck, UserX, Shield } from 'lucide-vue-next'

const userStats = [
  { label: '总用户数', value: 128, icon: UsersIcon, color: '#3B82F6' },
  { label: '活跃用户', value: 89, icon: UserCheck, color: '#22C55E' },
  { label: '管理员', value: 5, icon: Shield, color: '#F59E0B' },
]
</script>

<template>
  <AppLayout>
    <div class="users-page">
      <h2 class="page-title">用户管理</h2>
      <p class="page-desc">此页面需要管理员权限访问</p>

      <div class="stats-grid">
        <div v-for="stat in userStats" :key="stat.label" class="stat-card">
          <div class="stat-icon" :style="{ backgroundColor: stat.color + '20' }">
            <component :is="stat.icon" :size="24" :style="{ color: stat.color }" />
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ stat.value }}</span>
            <span class="stat-label">{{ stat.label }}</span>
          </div>
        </div>
      </div>

      <div class="coming-soon">
        <p>用户管理功能开发中...</p>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.users-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #F8FAFC;
}

.page-desc {
  font-size: 14px;
  color: #64748B;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.stat-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #F8FAFC;
}

.stat-label {
  font-size: 14px;
  color: #64748B;
}

.coming-soon {
  padding: 64px;
  text-align: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: #64748B;
}
</style>