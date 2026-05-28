<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import { documentsApi, knowledgeBasesApi } from '@/api'
import { Upload, FileText, Trash2, Check, X } from 'lucide-vue-next'

interface Document {
  id: string
  filename: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  chunk_count: number
  created_at: string
}

const route = useRoute()
const kbId = computed(() => route.params.id as string)

const knowledgeBase = ref<any>(null)
const documents = ref<Document[]>([])
const loading = ref(true)
const uploading = ref(false)
const uploadFile = ref<File | null>(null)

onMounted(async () => {
  await Promise.all([loadKnowledgeBase(), loadDocuments()])
})

async function loadKnowledgeBase() {
  try {
    const response = await knowledgeBasesApi.get(kbId.value)
    knowledgeBase.value = response.data
  } catch (error) {
    console.error('Failed to load knowledge base:', error)
  }
}

async function loadDocuments() {
  try {
    const response = await documentsApi.list(kbId.value)
    documents.value = response.data
  } catch (error) {
    console.error('Failed to load documents:', error)
  } finally {
    loading.value = false
  }
}

function handleFileSelect(event: Event) {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    uploadFile.value = target.files[0]
  }
}

async function handleUpload() {
  if (!uploadFile.value) return

  uploading.value = true
  try {
    await documentsApi.upload(kbId.value, uploadFile.value)
    uploadFile.value = null
    await loadDocuments()
  } catch (error) {
    console.error('Failed to upload document:', error)
  } finally {
    uploading.value = false
  }
}

async function handleDelete(docId: string) {
  if (confirm('确定要删除此文档吗？')) {
    try {
      await documentsApi.delete(kbId.value, docId)
      await loadDocuments()
    } catch (error) {
      console.error('Failed to delete document:', error)
    }
  }
}

const statusColors = {
  pending: '#F59E0B',
  processing: '#3B82F6',
  completed: '#22C55E',
  failed: '#EF4444',
}

const statusIcons = {
  pending: '⏳',
  processing: '⚙️',
  completed: '✓',
  failed: '✗',
}
</script>

<template>
  <AppLayout>
    <div class="page-header">
      <div>
        <RouterLink to="/knowledge-bases" class="back-link">
          ← 返回知识库列表
        </RouterLink>
        <h2 class="page-title">{{ knowledgeBase?.name || '文档管理' }}</h2>
      </div>
    </div>

    <div class="upload-section">
      <div class="upload-area">
        <input
          type="file"
          @change="handleFileSelect"
          accept=".pdf,.doc,.docx,.txt,.md,.html"
          class="file-input"
        />
        <div class="upload-content">
          <Upload :size="32" class="upload-icon" />
          <p class="upload-text">
            {{ uploadFile ? uploadFile.name : '点击或拖拽文件到此处上传' }}
          </p>
          <p class="upload-hint">支持 PDF, Word, TXT, Markdown, HTML 格式</p>
        </div>
      </div>
      <Button
        v-if="uploadFile"
        :loading="uploading"
        @click="handleUpload"
        class="upload-btn"
      >
        上传文档
      </Button>
    </div>

    <div v-if="loading" class="loading">加载中...</div>

    <div v-else class="documents-table">
      <table class="table">
        <thead>
          <tr>
            <th>文件名</th>
            <th>状态</th>
            <th>分块数</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="doc in documents" :key="doc.id">
            <td>
              <div class="filename">
                <FileText :size="16" class="file-icon" />
                {{ doc.filename }}
              </div>
            </td>
            <td>
              <span
                class="status-badge"
                :style="{ backgroundColor: statusColors[doc.status] + '20', color: statusColors[doc.status] }"
              >
                {{ doc.status }}
              </span>
            </td>
            <td>{{ doc.chunk_count }}</td>
            <td>{{ new Date(doc.created_at).toLocaleString() }}</td>
            <td>
              <button
                class="delete-btn"
                @click="handleDelete(doc.id)"
              >
                <Trash2 :size="16" />
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="documents.length === 0" class="empty-state">
        <FileText :size="48" class="empty-icon" />
        <p class="empty-text">暂无文档，上传文档开始构建知识库</p>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.page-header {
  margin-bottom: 24px;
}

.back-link {
  color: #64748B;
  text-decoration: none;
  font-size: 14px;
  margin-bottom: 8px;
  display: inline-block;
}

.back-link:hover {
  color: #22C55E;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #F8FAFC;
}

.upload-section {
  display: flex;
  gap: 16px;
  margin-bottom: 32px;
}

.upload-area {
  flex: 1;
  position: relative;
  border: 2px dashed rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  padding: 32px;
  text-align: center;
  cursor: pointer;
  transition: all 200ms ease;
}

.upload-area:hover {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

.file-input {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0;
  cursor: pointer;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.upload-icon {
  color: #64748B;
}

.upload-text {
  font-size: 14px;
  color: #F8FAFC;
}

.upload-hint {
  font-size: 12px;
  color: #64748B;
}

.upload-btn {
  align-self: center;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  color: #64748B;
}

.documents-table {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  overflow: hidden;
}

.table {
  width: 100%;
  border-collapse: collapse;
}

.table th,
.table td {
  padding: 16px;
  text-align: left;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.table th {
  font-size: 12px;
  font-weight: 600;
  color: #64748B;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.table td {
  font-size: 14px;
  color: #F8FAFC;
}

.filename {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-icon {
  color: #64748B;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 9999px;
  font-size: 12px;
  font-weight: 500;
}

.delete-btn {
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

.delete-btn:hover {
  background: rgba(239, 68, 68, 0.1);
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
</style>