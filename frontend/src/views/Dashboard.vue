<script setup lang="ts">
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import { dashboardApi } from '@/api'
import { Database, FileText, MessageSquare, TrendingUp } from 'lucide-vue-next'

const stats = ref({
  totalKnowledgeBases: 0,
  totalDocuments: 0,
  totalChats: 0,
  weeklyNewChats: 0,
})

const loading = ref(true)

onMounted(async () => {
  try {
    const response = await dashboardApi.getStats()
    stats.value = response.data
  } catch (error) {
    console.error('Failed to load stats:', error)
  } finally {
    loading.value = false
  }
})

const statCards = [
  { label: '知识库总数', key: 'totalKnowledgeBases', icon: Database, color: '#22C55E' },
  { label: '文档总数', key: 'totalDocuments', icon: FileText, color: '#3B82F6' },
  { label: '对话总数', key: 'totalChats', icon: MessageSquare, color: '#F59E0B' },
  { label: '本周新增', key: 'weeklyNewChats', icon: TrendingUp, color: '#8B5CF6' },
]
</script>

<template>
  <AppLayout>
    <div v-if="loading" class="loading">加载中...</div>

    <div v-else class="dashboard">
      <div class="stats-grid">
        <div v-for="card in statCards" :key="card.key" class="stat-card">
          <div class="stat-icon" :style="{ backgroundColor: card.color + '20' }">
            <component :is="card.icon" :size="24" :style="{ color: card.color }" />
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ stats[card.key as keyof typeof stats] }}</span>
            <span class="stat-label">{{ card.label }}</span>
          </div>
        </div>
      </div>

      <div class="actions-section">
        <h2 class="section-title">快速操作</h2>
        <div class="actions-grid">
          <RouterLink to="/knowledge-bases" class="action-card">
            <Database :size="32" class="action-icon" />
            <span class="action-title">管理知识库</span>
            <span class="action-desc">创建、编辑和管理知识库</span>
          </RouterLink>

          <RouterLink to="/chat" class="action-card">
            <MessageSquare :size="32" class="action-icon" />
            <span class="action-title">智能问答</span>
            <span class="action-desc">开始与知识库对话</span>
          </RouterLink>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  color: #64748B;
}

.dashboard {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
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

.actions-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #F8FAFC;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.action-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 32px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  cursor: pointer;
  transition: all 200ms ease;
  text-decoration: none;
}

.action-card:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(34, 197, 94, 0.3);
  transform: translateY(-2px);
}

.action-icon {
  color: #22C55E;
}

.action-title {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
}

.action-desc {
  font-size: 14px;
  color: #64748B;
}

@media (max-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>