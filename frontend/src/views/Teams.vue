<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import { teamsApi } from '@/api'
import type { Team, TeamForm } from '@/types'
import { Users, ChevronLeft, ChevronRight, Plus } from 'lucide-vue-next'

const teams = ref<Team[]>([])
const loading = ref(true)
const showModal = ref(false)
const editingTeam = ref<Team | null>(null)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const form = ref<TeamForm>({
  name: '',
  description: '',
})

onMounted(async () => {
  await loadTeams()
})

async function loadTeams() {
  try {
    const response = await teamsApi.list(page.value, pageSize.value)
    const data = response.data.data || response.data
    teams.value = (data.items || data) as Team[]
    total.value = data.total || 0
  } catch (err) {
    console.error('Failed to load teams:', err)
  } finally {
    loading.value = false
  }
}

function goToPage(p: number) {
  page.value = p
  loading.value = true
  loadTeams()
}

function openCreateModal() {
  editingTeam.value = null
  form.value = { name: '', description: '' }
  showModal.value = true
}

function openEditModal(team: Team) {
  editingTeam.value = team
  form.value = {
    name: team.name,
    description: team.description || '',
  }
  showModal.value = true
}

async function handleSubmit() {
  try {
    if (editingTeam.value) {
      await teamsApi.update(editingTeam.value.id, form.value)
    } else {
      await teamsApi.create(form.value)
    }
    showModal.value = false
    page.value = 1
    await loadTeams()
  } catch (err) {
    console.error('Failed to save team:', err)
  }
}

async function handleDelete(id: string) {
  if (confirm('确定要删除此团队吗？')) {
    try {
      await teamsApi.delete(id)
      page.value = 1
      await loadTeams()
    } catch (err) {
      console.error('Failed to delete team:', err)
    }
  }
}
</script>

<template>
  <AppLayout>
    <div class="teams-page">
      <div class="section-header">
        <h2 class="section-title">团队管理</h2>
        <button class="create-btn" @click="openCreateModal">
          <Plus :size="16" />
          创建团队
        </button>
      </div>

      <div v-if="loading" class="loading">加载中...</div>

      <div v-else-if="teams.length === 0" class="empty-state">
        <Users :size="48" class="empty-icon" />
        <p class="empty-text">暂无团队</p>
        <p class="empty-desc">点击上方按钮创建团队</p>
      </div>

      <div v-else class="team-list">
        <div
          v-for="team in teams"
          :key="team.id"
          class="team-card"
        >
          <div class="team-info">
            <div class="team-icon">
              <Users :size="24" />
            </div>
            <div class="team-details">
              <div class="team-name">{{ team.name }}</div>
              <div class="team-meta">
                <span>成员: {{ team.memberCount ?? '-' }}人</span>
                <span>知识库: {{ team.kbCount ?? '-' }}个</span>
              </div>
            </div>
          </div>
          <div class="team-actions">
            <button class="team-action-btn" @click="openEditModal(team)">
              编辑
            </button>
            <button class="team-action-btn delete" @click="handleDelete(team.id)">
              删除
            </button>
          </div>
        </div>
      </div>

      <div v-if="!loading && total > 0" class="pagination">
        <button
          class="pagination-btn"
          :disabled="page === 1"
          @click="goToPage(page - 1)"
        >
          <ChevronLeft :size="16" />
        </button>

        <template v-for="p in totalPages" :key="p">
          <button
            v-if="p === 1 || p === totalPages || Math.abs(p - page) <= 2"
            class="pagination-btn"
            :class="{ active: p === page }"
            @click="goToPage(p)"
          >
            {{ p }}
          </button>
          <span
            v-else-if="p === 2 || p === totalPages - 1"
            class="pagination-ellipsis"
          >...</span>
        </template>

        <button
          class="pagination-btn"
          :disabled="page === totalPages"
          @click="goToPage(page + 1)"
        >
          <ChevronRight :size="16" />
        </button>

        <span class="pagination-info">
          共 <strong>{{ total }}</strong> 条，每页 <strong>{{ pageSize }}</strong> 条
        </span>
      </div>

      <div v-if="showModal" class="modal-overlay" @click="showModal = false">
        <div class="modal" @click.stop>
          <h3 class="modal-title">
            {{ editingTeam ? '编辑团队' : '创建团队' }}
          </h3>
          <form @submit.prevent="handleSubmit" class="modal-form">
            <div class="form-group">
              <label class="form-label">名称</label>
              <Input
                v-model="form.name"
                type="text"
                placeholder="输入团队名称"
                required
              />
            </div>
            <div class="form-group">
              <label class="form-label">描述</label>
              <Input
                v-model="form.description"
                type="text"
                placeholder="输入团队描述（可选）"
              />
            </div>
            <div class="modal-actions">
              <Button variant="outline" @click="showModal = false">取消</Button>
              <Button type="submit">保存</Button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<style>
.teams-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #F8FAFC;
}

.create-btn {
  padding: 12px 20px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #FFFFFF;
  font-weight: 600;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  border: none;
  transition: all 200ms ease;
}

.create-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  color: #64748B;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 128px 24px;
  min-height: 400px;
}

.empty-icon {
  color: #64748B;
}

.empty-text {
  font-size: 16px;
  color: #F8FAFC;
}

.empty-desc {
  font-size: 14px;
  color: #64748B;
}

.team-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-width: 800px;
}

.team-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 20px;
  transition: all 200ms ease;
}

.team-card:hover {
  border-color: #22C55E;
  transform: translateX(4px);
}

.team-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.team-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  background: rgba(34, 197, 94, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #22C55E;
  flex-shrink: 0;
}

.team-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.team-name {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
}

.team-meta {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #94A3B8;
}

.team-actions {
  display: flex;
  gap: 8px;
}

.team-action-btn {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: none;
  border-radius: 8px;
  color: #94A3B8;
  font-size: 13px;
  cursor: pointer;
  transition: all 150ms ease;
}

.team-action-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.team-action-btn.delete:hover {
  background: rgba(239, 68, 68, 0.15);
  color: #EF4444;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.pagination-btn {
  min-width: 36px;
  height: 36px;
  padding: 0 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #64748B;
  font-size: 14px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 150ms ease;
}

.pagination-btn:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
  border-color: rgba(255, 255, 255, 0.2);
}

.pagination-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.pagination-btn.active {
  background: rgba(34, 197, 94, 0.15);
  border-color: #22C55E;
  color: #22C55E;
}

.pagination-ellipsis {
  color: #64748B;
  padding: 0 8px;
}

.pagination-info {
  font-size: 14px;
  color: #64748B;
  margin-left: 16px;
}

.pagination-info strong {
  color: #F8FAFC;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 32px;
  width: 440px;
  max-width: 90%;
}

.modal-title {
  font-size: 18px;
  font-weight: 600;
  color: #F8FAFC;
  margin-bottom: 24px;
}

.modal-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #F8FAFC;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 8px;
}
</style>