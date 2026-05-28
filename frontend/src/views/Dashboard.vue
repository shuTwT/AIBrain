<script setup lang="ts">
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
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
  { 
    label: '知识库总数', 
    key: 'totalKnowledgeBases', 
    icon: Database,
    change: '+12%',
    positive: true 
  },
  { 
    label: '文档总数', 
    key: 'totalDocuments', 
    icon: FileText,
    change: '+25%',
    positive: true 
  },
  { 
    label: '对话总数', 
    key: 'totalChats', 
    icon: MessageSquare,
    change: '+8%',
    positive: true 
  },
  { 
    label: '本周新增', 
    key: 'weeklyNewChats', 
    icon: TrendingUp,
    change: '-3%',
    positive: false 
  },
]
</script>

<template>
  <AppLayout>
    <div v-if="loading" class="loading">加载中...</div>

    <div v-else class="dashboard">
      <div class="kpi-grid">
        <div v-for="card in statCards" :key="card.key" class="kpi-card">
          <div class="kpi-header">
            <component :is="card.icon" :size="24" class="kpi-icon" />
            <span class="kpi-label">{{ card.label }}</span>
          </div>
          <div class="kpi-value">{{ stats[card.key as keyof typeof stats] }}</div>
          <div class="kpi-change" :class="{ negative: !card.positive }">
            {{ card.change }}
          </div>
        </div>
      </div>

      <div class="charts-grid">
        <div class="chart-card">
          <h3 class="chart-title">近 30 天问答趋势</h3>
          <div class="chart-placeholder">
            <div class="placeholder-line" />
            <div class="placeholder-line" />
            <div class="placeholder-line" />
          </div>
        </div>

        <div class="chart-card">
          <h3 class="chart-title">知识库文档分布</h3>
          <div class="chart-placeholder">
            <div class="placeholder-bar" />
            <div class="placeholder-bar" />
            <div class="placeholder-bar" />
          </div>
        </div>
      </div>

      <div class="recent-section">
        <h3 class="section-title">近期热门问题</h3>
        <div class="questions-list">
          <div class="question-item">
            <span class="question-text">如何配置 Embedding 模型？</span>
            <span class="question-count">42 次提问</span>
          </div>
          <div class="question-item">
            <span class="question-text">文档上传后多久可以检索？</span>
            <span class="question-count">38 次提问</span>
          </div>
          <div class="question-item">
            <span class="question-text">如何管理团队成员权限？</span>
            <span class="question-count">35 次提问</span>
          </div>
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

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.kpi-card {
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  border: 1px solid rgba(34, 197, 94, 0.2);
  border-radius: 12px;
  padding: 24px;
  transition: all 200ms ease;
}

.kpi-card:hover {
  border-color: rgba(34, 197, 94, 0.4);
  transform: translateY(-2px);
}

.kpi-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.kpi-icon {
  color: #64748B;
}

.kpi-label {
  font-size: 14px;
  color: #64748B;
}

.kpi-value {
  font-size: 36px;
  font-weight: 700;
  color: #22C55E;
  line-height: 1;
  margin-bottom: 8px;
}

.kpi-change {
  font-size: 12px;
  color: #22C55E;
}

.kpi-change.negative {
  color: #EF4444;
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.chart-card {
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 24px;
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
  margin-bottom: 24px;
}

.chart-placeholder {
  height: 200px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  align-items: center;
  justify-content: center;
}

.placeholder-line {
  width: 100%;
  height: 2px;
  background: rgba(34, 197, 94, 0.3);
  border-radius: 2px;
}

.placeholder-bar {
  width: 60%;
  height: 30px;
  background: rgba(34, 197, 94, 0.2);
  border-radius: 4px;
}

.recent-section {
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 24px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
  margin-bottom: 24px;
}

.questions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.question-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
}

.question-text {
  font-size: 14px;
  color: #F8FAFC;
}

.question-count {
  font-size: 12px;
  color: #64748B;
}

@media (max-width: 1024px) {
  .kpi-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .charts-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .kpi-grid {
    grid-template-columns: 1fr;
  }
}
</style>