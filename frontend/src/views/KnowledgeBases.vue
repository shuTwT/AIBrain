<script setup lang="ts">
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import { knowledgeBasesApi } from '@/api'
import { Plus, Database, Settings, Trash2 } from 'lucide-vue-next'

interface KnowledgeBase {
  id: string
  name: string
  description: string
  document_count: number
  embedding_model: string
  created_at: string
}

const knowledgeBases = ref<KnowledgeBase[]>([])
const loading = ref(true)
const showModal = ref(false)
const editingKb = ref<KnowledgeBase | null>(null)

const form = ref({
  name: '',
  description: '',
  embedding_model: 'Qwen/Qwen3-Embedding-8B',
})

onMounted(async () => {
  await loadKnowledgeBases()
})

async function loadKnowledgeBases() {
  try {
    const response = await knowledgeBasesApi.list()
    knowledgeBases.value = response.data
  } catch (error) {
    console.error('Failed to load knowledge bases:', error)
  } finally {
    loading.value = false
  }
}

function openCreateModal() {
  editingKb.value = null
  form.value = {
    name: '',
    description: '',
    embedding_model: 'Qwen/Qwen3-Embedding-8B',
  }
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
  } catch (error) {
    console.error('Failed to save knowledge base:', error)
  }
}

async function handleDelete(id: string) {
  if (confirm('确定要删除此知识库吗？所有文档将被删除。')) {
    try {
      await knowledgeBasesApi.delete(id)
      await loadKnowledgeBases()
    } catch (error) {
      console.error('Failed to delete knowledge base:', error)
    }
  }
}
</script>

<template>
  <AppLayout>
    <div class="page-header">
      <h2 class="page-title">知识库管理</h2>
      <Button @click="openCreateModal">
        <Plus :size="16" />
        创建知识库
      </Button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>

    <div v-else class="kb-grid">
      <RouterLink
        v-for="kb in knowledgeBases"
        :key="kb.id"
        :to="`/knowledge-bases/${kb.id}/documents`"
        class="kb-card"
      >
        <div class="kb-header">
          <Database :size="24" class="kb-icon" />
          <h3 class="kb-name">{{ kb.name }}</h3>
        </div>
        <p class="kb-description">{{ kb.description || '暂无描述' }}</p>
        <div class="kb-meta">
          <span class="kb-count">{{ kb.document_count }} 文档</span>
          <span class="kb-model">{{ kb.embedding_model }}</span>
        </div>
        <div class="kb-actions">
          <button class="action-btn" @click.prevent="openEditModal(kb)">
            <Settings :size="16" />
          </button>
          <button
            class="action-btn delete-btn"
            @click.prevent="handleDelete(kb.id)"
          >
            <Trash2 :size="16" />
          </button>
        </div>
      </RouterLink>

      <div v-if="knowledgeBases.length === 0" class="empty-state">
        <Database :size="48" class="empty-icon" />
        <p class="empty-text">暂无知识库，点击上方按钮创建</p>
      </div>
    </div>

    <div v-if="showModal" class="modal-overlay" @click="showModal = false">
      <div class="modal" @click.stop>
        <h3 class="modal-title">
          {{ editingKb ? '编辑知识库' : '创建知识库' }}
        </h3>
        <form @submit.prevent="handleSubmit" class="modal-form">
          <div class="form-group">
            <label class="form-label">名称</label>
            <input
              v-model="form.name"
              type="text"
              class="form-input"
              placeholder="输入知识库名称"
              required
            />
          </div>
          <div class="form-group">
            <label class="form-label">描述</label>
            <textarea
              v-model="form.description"
              class="form-input form-textarea"
              placeholder="输入知识库描述"
            />
          </div>
          <div class="form-group">
            <label class="form-label">Embedding 模型</label>
            <select v-model="form.embedding_model" class="form-input">
              <option>Qwen/Qwen3-Embedding-8B</option>
              <option>text-embedding-ada-002</option>
            </select>
          </div>
          <div class="modal-actions">
            <Button variant="outline" @click="showModal = false">
              取消
            </Button>
            <Button type="submit">
              {{ editingKb ? '保存' : '创建' }}
            </Button>
          </div>
        </form>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #F8FAFC;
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
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.kb-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 24px;
  cursor: pointer;
  transition: all 200ms ease;
  text-decoration: none;
}

.kb-card:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(34, 197, 94, 0.3);
}

.kb-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.kb-icon {
  color: #22C55E;
}

.kb-name {
  font-size: 18px;
  font-weight: 600;
  color: #F8FAFC;
}

.kb-description {
  font-size: 14px;
  color: #64748B;
  margin-bottom: 16px;
}

.kb-meta {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #64748B;
}

.kb-actions {
  display: flex;
  gap: 8px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.action-btn {
  padding: 8px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #64748B;
  cursor: pointer;
  transition: all 150ms ease;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #F8FAFC;
}

.delete-btn:hover {
  color: #EF4444;
  border-color: #EF4444;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 64px;
}

.empty-icon {
  color: #64748B;
}

.empty-text {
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
  width: 400px;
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

.form-input {
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
}

.form-input:focus {
  outline: none;
  border-color: #22C55E;
}

.form-textarea {
  min-height: 80px;
  resize: vertical;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

@media (max-width: 1024px) {
  .kb-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .kb-grid {
    grid-template-columns: 1fr;
  }
}
</style>