<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import Card from '@/components/ui/Card.vue'
import { dashboardApi } from '@/api'
import type { DashboardStats, DashboardTrends } from '@/types'
import { AlertCircle, RefreshCw } from 'lucide-vue-next'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
  type ChartData,
  type ChartOptions,
  type TooltipItem,
} from 'chart.js'
import { Line, Bar } from 'vue-chartjs'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, Filler)

const stats = ref<DashboardStats>({
  totalKnowledgeBases: 0,
  totalDocuments: 0,
  totalSessions: 0,
  weeklySessions: 0,
})

const trends = ref<DashboardTrends>({
  dailySessions: [],
  kbDocumentDistribution: [],
  hotQuestions: [],
})

const loading = ref(true)
const error = ref<string | null>(null)

const statCards = [
  {
    label: '知识库总数',
    key: 'totalKnowledgeBases' as const,
    change: '本周',
    negative: false,
  },
  {
    label: '文档总数',
    key: 'totalDocuments' as const,
    change: '本周',
    negative: false,
  },
  {
    label: '对话总数',
    key: 'totalSessions' as const,
    change: '本周',
    negative: false,
  },
  {
    label: '本周新增对话',
    key: 'weeklySessions' as const,
    change: '本周',
    negative: false,
  },
]

const commonFont = { family: 'Inter, sans-serif' }

const trendData = computed<ChartData<'line'>>(() => ({
  labels: trends.value.dailySessions.map((d) => d.date.slice(-5)),
  datasets: [
    {
      data: trends.value.dailySessions.map((d) => d.count),
      borderColor: '#22C55E',
      backgroundColor: (ctx) => {
        if (!ctx.chart.canvas) return 'rgba(34,197,94,0)'
        const gradient = ctx.chart.ctx.createLinearGradient(0, 0, 0, ctx.chart.height)
        gradient.addColorStop(0, 'rgba(34,197,94,0.15)')
        gradient.addColorStop(1, 'rgba(34,197,94,0.01)')
        return gradient
      },
      fill: true,
      tension: 0.3,
      pointBackgroundColor: '#22C55E',
      pointRadius: 3,
      pointHoverRadius: 5,
      pointHoverBackgroundColor: '#22C55E',
      borderWidth: 2,
    },
  ],
}))

const trendOptions = computed<ChartOptions<'line'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: { intersect: false, mode: 'index' },
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#1E293B',
      titleColor: '#F8FAFC',
      bodyColor: '#22C55E',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      padding: 12,
      titleFont: commonFont,
      bodyFont: commonFont,
      displayColors: false,
      callbacks: {
        label: (item: TooltipItem<'line'>) => `${item.parsed.y} 次对话`,
      },
    },
  },
  scales: {
    x: {
      grid: { color: 'rgba(255,255,255,0.05)' },
      ticks: { color: '#64748B', font: { ...commonFont, size: 11 }, maxTicksLimit: 10 },
      border: { display: false },
    },
    y: {
      grid: { color: 'rgba(255,255,255,0.05)' },
      ticks: { color: '#64748B', font: { ...commonFont, size: 11 }, padding: 8 },
      border: { display: false },
      beginAtZero: true,
    },
  },
}))

const distData = computed<ChartData<'bar'>>(() => ({
  labels: trends.value.kbDocumentDistribution.map((d) => d.name),
  datasets: [
    {
      data: trends.value.kbDocumentDistribution.map((d) => d.count),
      backgroundColor: (ctx) => {
        if (!ctx.chart.canvas) return '#22C55E'
        const gradient = ctx.chart.ctx.createLinearGradient(ctx.chart.width, 0, 0, 0)
        gradient.addColorStop(0, '#16A34A')
        gradient.addColorStop(1, '#22C55E')
        return gradient
      },
      borderRadius: 4,
      borderSkipped: false,
    },
  ],
}))

const distOptions = computed<ChartOptions<'bar'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  indexAxis: 'y',
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#1E293B',
      titleColor: '#F8FAFC',
      bodyColor: '#22C55E',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      padding: 12,
      titleFont: commonFont,
      bodyFont: commonFont,
      displayColors: false,
      callbacks: {
        label: (item: TooltipItem<'bar'>) => `${item.parsed.x} 个文档`,
      },
    },
  },
  scales: {
    x: {
      grid: { color: 'rgba(255,255,255,0.05)' },
      ticks: { color: '#64748B', font: { ...commonFont, size: 11 } },
      border: { display: false },
      beginAtZero: true,
    },
    y: {
      grid: { display: false },
      ticks: { color: '#F8FAFC', font: { ...commonFont, size: 12 }, padding: 8 },
      border: { display: false },
    },
  },
}))

async function loadData() {
  loading.value = true
  error.value = null
  try {
    const [statsRes, trendsRes] = await Promise.all([
      dashboardApi.getStats(),
      dashboardApi.getTrends(),
    ])
    stats.value = statsRes.data.data
    trends.value = trendsRes.data.data
  } catch (err) {
    error.value = '无法获取统计数据，请稍后重试'
    console.error('Failed to load dashboard:', err)
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<template>
  <AppLayout>
    <div class="dashboard">
      <div v-if="loading" class="dashboard-loading">
        <div class="kpi-grid">
          <div v-for="n in 4" :key="n" class="kpi-skeleton" />
        </div>
      </div>

      <div v-else-if="error" class="dashboard-error">
        <AlertCircle :size="48" class="error-icon" />
        <p class="error-text">{{ error }}</p>
        <button class="error-retry" @click="loadData">
          <RefreshCw :size="16" />
          重新加载
        </button>
      </div>

      <template v-else>
        <div class="kpi-grid">
          <Card v-for="card in statCards" :key="card.key" class="kpi-card">
            <div class="kpi-value">{{ stats[card.key].toLocaleString() }}</div>
            <div class="kpi-label">{{ card.label }}</div>
            <div
              v-if="card.change"
              class="kpi-change"
              :class="{ negative: card.negative }"
            >
              {{ card.negative ? '↓' : '↑' }} {{ stats.weeklySessions.toLocaleString() }} {{ card.change }}
            </div>
          </Card>
        </div>

        <div class="charts-grid">
          <Card class="chart-card">
            <h3 class="chart-title">近 30 天问答趋势</h3>
            <div v-if="trends.dailySessions.length === 0" class="chart-empty">暂无数据</div>
            <div v-else class="chart-canvas-wrapper">
              <Line :data="trendData" :options="trendOptions" />
            </div>
          </Card>

          <Card class="chart-card">
            <h3 class="chart-title">知识库文档分布 Top 10</h3>
            <div v-if="trends.kbDocumentDistribution.length === 0" class="chart-empty">暂无数据</div>
            <div v-else class="chart-canvas-wrapper">
              <Bar :data="distData" :options="distOptions" />
            </div>
          </Card>
        </div>

        <Card class="questions-card">
          <h3 class="chart-title">近期热门问题 Top 10</h3>
          <div v-if="trends.hotQuestions.length === 0" class="chart-empty">暂无数据</div>
          <div v-else class="questions-list">
            <div
              v-for="(item, idx) in trends.hotQuestions"
              :key="idx"
              class="question-item"
              role="button"
              tabindex="0"
            >
              <span class="question-rank" :class="{ 'top-3': idx < 3 }">{{ idx + 1 }}</span>
              <span class="question-text" :title="item.question">{{ item.question }}</span>
              <span class="question-count">{{ item.count }}次</span>
            </div>
          </div>
        </Card>
      </template>
    </div>
  </AppLayout>
</template>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.dashboard-loading {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.kpi-skeleton {
  background: linear-gradient(90deg, #1E293B 25%, #334155 50%, #1E293B 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 12px;
  height: 120px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.kpi-card {
  border: 1px solid rgba(34, 197, 94, 0.2);
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  padding: 24px;
}

.kpi-card:hover {
  border-color: rgba(34, 197, 94, 0.4);
  transform: translateY(-2px);
}

.kpi-value {
  font-size: 36px;
  font-weight: 700;
  color: #22C55E;
  line-height: 1;
  margin-bottom: 8px;
}

.kpi-label {
  font-size: 14px;
  color: #64748B;
}

.kpi-change {
  font-size: 12px;
  color: #22C55E;
  margin-top: 8px;
}

.kpi-change.negative {
  color: #EF4444;
}

.dashboard-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  min-height: 400px;
  color: #64748B;
}

.error-icon {
  color: #EF4444;
}

.error-text {
  font-size: 16px;
  color: #F8FAFC;
}

.error-retry {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
  border: 1px solid rgba(34, 197, 94, 0.2);
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: all 200ms ease;
}

.error-retry:hover {
  background: rgba(34, 197, 94, 0.2);
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.chart-card {
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 24px;
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
  margin: 0 0 24px 0;
}

.chart-empty {
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748B;
  font-size: 14px;
}

.chart-canvas-wrapper {
  height: 280px;
  position: relative;
}

.questions-card {
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 24px;
}

.questions-list {
  display: flex;
  flex-direction: column;
}

.question-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  cursor: pointer;
  transition: background 200ms ease;
}

.question-item:last-child {
  border-bottom: none;
}

.question-item:hover {
  background: rgba(34, 197, 94, 0.05);
}

.question-rank {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
  font-size: 12px;
  font-weight: 600;
  border-radius: 6px;
  flex-shrink: 0;
}

.question-rank.top-3 {
  background: #22C55E;
  color: #0F172A;
}

.question-text {
  flex: 1;
  font-size: 14px;
  color: #F8FAFC;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.question-count {
  font-size: 12px;
  color: #64748B;
  flex-shrink: 0;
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
