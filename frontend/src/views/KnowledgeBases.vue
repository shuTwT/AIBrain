<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import { knowledgeBasesApi } from '@/api'
import type { KnowledgeBase, KnowledgeBaseForm } from '@/types'
import { Plus, Search, BookOpen, FileText, Users, ChevronLeft, ChevronRight } from 'lucide-vue-next'

const router = useRouter()

const knowledgeBases = ref<KnowledgeBase[]>([])
const loading = ref(true)
const searchQuery = ref('')
const showModal = ref(false)
const editingKb = ref<KnowledgeBase | null>(null)
const page = ref(1)
const pageSize = ref(5)
const total = ref(0)

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const form = ref<KnowledgeBaseForm>({
  name: '',
  description: '',
  embedding_model: 'Qwen/Qwen3-Embedding-8B',
})

onMounted(async () => {
  await loadKnowledgeBases()
})

async function loadKnowledgeBases() {
  try {
    const response = await knowledgeBasesApi.list(page.value, pageSize.value)
    const data = response.data.data || response.data
    knowledgeBases.value = (data.items || data) as KnowledgeBase[]
    total.value = data.total || 0
  } catch (err) {
    console.error('Failed to load knowledge bases:', err)
  } finally {
    loading.value = false
  }
}

function goToPage(p: number) {
  page.value = p
  loading.value = true
  loadKnowledgeBases()
}

function openCreateModal() {
  editingKb.value = null
  form.value = { name: '', description: '', embedding_model: 'Qwen/Qwen3-Embedding-8B' }
  showModal.value = true
}

function openEditModal(kb: KnowledgeBase) {
  editingKb.value = kb
  form.value = {
    name: kb.name,
    description: kb.description,
    embedding_model: kb.embedding_model,
  }
  showModal.value = true
}

async function handleSubmit() {
  try {
    if (editingKb.value) {
      await knowledgeBasesApi.update(editingKb.value.id, form.value)
    } else {
      await knowledgeBasesApi.create(form.value)
    }
    showModal.value = false
    await loadKnowledgeBases()
  } catch (err) {
    console.error('Failed to save knowledge base:', err)
  }
}

async function handleDelete(id: string) {
  if (confirm('确定要删除此知识库吗？所有文档将被删除。')) {
    try {
      await knowledgeBasesApi.delete(id)
      await loadKnowledgeBases()
    } catch (err) {
      console.error('Failed to delete knowledge base:', err)
    }
  }
}

function enterKnowledgeBase(id: string) {
  router.push(`/knowledge-bases/${id}/documents`)
}
</script>

<template>
  <AppLayout>
    <div class="page-header">
      <h1 class="page-title">知识库管理</h1>
      <div class="header-actions">
        <button class="create-btn" @click="openCreateModal">
          <Plus :size="16" />
          创建知识库
        </button>
      </div>
    </div>

    <div class="search-bar">
      <Search :size="16" class="search-icon" />
      <input
        v-model="searchQuery"
        type="text"
        placeholder="搜索知识库..."
      />
    </div>

    <div v-if="loading" class="loading">加载中...</div>

    <div v-else-if="knowledgeBases.length === 0" class="empty-state">
      <BookOpen :size="48" class="empty-icon" />
      <p class="empty-text">暂无知识库</p>
      <p class="empty-desc">点击上方"创建知识库"按钮开始</p>
    </div>

    <div v-else class="kb-grid">
      <div
        v-for="kb in knowledgeBases"
        :key="kb.id"
        class="kb-card"
        :class="{ archived: kb.status === 'archived' }"
      >
        <span class="kb-card-status" :class="kb.status || 'active'">
          {{ kb.status === 'archived' ? 'archived' : 'active' }}
        </span>

        <div class="kb-card-icon">
          <BookOpen :size="24" />
        </div>

        <div class="kb-card-name">{{ kb.name }}</div>
        <div class="kb-card-desc">{{ kb.description || '暂无描述' }}</div>

        <div class="kb-card-stats">
          <div class="kb-stat">
            <FileText :size="14" class="kb-stat-icon" />
            <span class="kb-stat-value">{{ kb.document_count }}</span>
            <span class="kb-stat-label">文档</span>
          </div>
          <div class="kb-stat">
            <Users :size="14" class="kb-stat-icon" />
            <span class="kb-stat-value">{{ kb.member_count ?? '-' }}</span>
            <span class="kb-stat-label">成员</span>
          </div>
        </div>

        <div class="kb-card-actions">
          <button class="kb-action-btn primary" @click="enterKnowledgeBase(kb.id)">
            进入
          </button>
          <button class="kb-action-btn secondary" @click="openEditModal(kb)">
            编辑
          </button>
          <button v-if="kb.status === 'archived'" class="kb-action-btn secondary" @click="handleDelete(kb.id)">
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
          {{ editingKb ? '编辑知识库' : '创建知识库' }}
        </h3>
        <form @submit.prevent="handleSubmit" class="modal-form">
          <div class="form-group">
            <label class="form-label">名称</label>
            <Input
              v-model="form.name"
              type="text"
              placeholder="输入知识库名称"
              required
            />
          </div>
          <div class="form-group">
            <label class="form-label">描述</label>
            <textarea
              v-model="form.description"
              class="form-textarea"
              placeholder="输入知识库描述"
            />
          </div>
          <div class="form-group">
            <label class="form-label">Embedding 模型</label>
            <select v-model="form.embedding_model" class="form-select" :disabled="!!editingKb">
              <option>Qwen/Qwen3-Embedding-8B</option>
              <option>text-embedding-ada-002</option>
            </select>
          </div>
          <div class="modal-actions">
            <Button variant="outline" @click="showModal = false">取消</Button>
            <Button type="submit">{{ editingKb ? '保存' : '创建' }}</Button>
          </div>
        </form>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #F8FAFC;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.create-btn {
  padding: 12px 20px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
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

.search-bar {
  margin-bottom: 24px;
  position: relative;
}

.search-bar input {
  width: 100%;
  max-width: 400px;
  padding: 12px 16px 12px 44px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #F8FAFC;
  font-size: 15px;
  transition: border-color 200ms ease;
}

.search-bar input:focus {
  border-color: #22C55E;
  outline: none;
}

.search-bar input::placeholder {
  color: #64748B;
}

.search-icon {
  position: absolute;
  left: 14px;
  top: 50%;
  transform: translateY(-50%);
  color: #64748B;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  color: #64748B;
}

.kb-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.kb-card {
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 200ms ease;
  position: relative;
}

.kb-card:hover {
  border-color: #22C55E;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.kb-card.archived {
  opacity: 0.6;
}

.kb-card.archived:hover {
  opacity: 0.8;
}

.kb-card-status {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

.kb-card-status.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.kb-card-status.archived {
  background: rgba(100, 116, 139, 0.2);
  color: #94A3B8;
}

.kb-card-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: rgba(34, 197, 94, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  color: #22C55E;
}

.kb-card-name {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
  margin-bottom: 4px;
}

.kb-card-desc {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 16px;
}

.kb-card-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.kb-stat {
  display: flex;
  align-items: center;
  gap: 6px;
}

.kb-stat-icon {
  color: #64748B;
}

.kb-stat-value {
  font-size: 14px;
  font-weight: 500;
  color: #F8FAFC;
}

.kb-stat-label {
  font-size: 12px;
  color: #64748B;
}

.kb-card-actions {
  display: flex;
  gap: 8px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.kb-action-btn {
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  border: none;
  transition: all 150ms ease;
}

.kb-action-btn.primary {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.kb-action-btn.primary:hover {
  background: rgba(34, 197, 94, 0.25);
}

.kb-action-btn.secondary {
  background: rgba(255, 255, 255, 0.05);
  color: #94A3B8;
}

.kb-action-btn.secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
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

.form-textarea {
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
}

.form-textarea:focus {
  outline: none;
  border-color: #22C55E;
}

.form-select {
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
}

.form-select:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-select:focus {
  outline: none;
  border-color: #22C55E;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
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
</style>
