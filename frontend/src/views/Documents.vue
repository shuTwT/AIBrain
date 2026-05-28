<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import { documentsApi, knowledgeBasesApi } from '@/api'
import type { Document, KnowledgeBase } from '@/types'
import {
  Upload,
  FileText,
  Search,
  Download,
  Trash2,
  RotateCcw,
  ChevronLeft,
  ChevronRight,
  Check,
  Clock,
  X,
  Loader2,
  ChevronLeft as ArrowLeft,
} from 'lucide-vue-next'

const route = useRoute()
const kbId = computed(() => route.params.id as string)

const knowledgeBase = ref<KnowledgeBase | null>(null)
const documents = ref<Document[]>([])
const loading = ref(true)
const uploading = ref(false)
const uploadFile = ref<File | null>(null)
const searchQuery = ref('')
const statusFilter = ref<string>('')
const page = ref(1)
const pageSize = ref(5)
const total = ref(0)
const isDragging = ref(false)

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const filterTabs = [
  { key: '', label: '全部' },
  { key: 'indexing', label: '索引中' },
  { key: 'indexed', label: '已完成' },
  { key: 'failed', label: '失败' },
]

onMounted(async () => {
  await Promise.all([loadKnowledgeBase(), loadDocuments()])
})

async function loadKnowledgeBase() {
  try {
    const response = await knowledgeBasesApi.get(kbId.value)
    knowledgeBase.value = response.data.data || response.data
  } catch (err) {
    console.error('Failed to load knowledge base:', err)
  }
}

async function loadDocuments() {
  try {
    const response = await documentsApi.list(kbId.value, page.value, pageSize.value, statusFilter.value)
    const data = response.data.data || response.data
    documents.value = (data.items || data) as Document[]
    total.value = data.total || 0
  } catch (err) {
    console.error('Failed to load documents:', err)
  } finally {
    loading.value = false
  }
}

function goToPage(p: number) {
  page.value = p
  loading.value = true
  loadDocuments()
}

function handleFileSelect(event: Event) {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    uploadFile.value = target.files[0]
  }
}

function handleDragOver(event: DragEvent) {
  event.preventDefault()
  isDragging.value = true
}

function handleDragLeave() {
  isDragging.value = false
}

function handleDrop(event: DragEvent) {
  event.preventDefault()
  isDragging.value = false
  if (event.dataTransfer?.files && event.dataTransfer.files[0]) {
    uploadFile.value = event.dataTransfer.files[0]
  }
}

async function handleUpload() {
  if (!uploadFile.value) return

  uploading.value = true
  try {
    await documentsApi.upload(kbId.value, uploadFile.value)
    uploadFile.value = null
    await loadDocuments()
  } catch (err) {
    console.error('Failed to upload document:', err)
  } finally {
    uploading.value = false
  }
}

async function handleDelete(docId: string) {
  if (confirm('确定要删除此文档吗？')) {
    try {
      await documentsApi.delete(docId)
      await loadDocuments()
    } catch (err) {
      console.error('Failed to delete document:', err)
    }
  }
}

async function handleDownload(doc: Document) {
  try {
    const response = await documentsApi.download(doc.id)
    const data = response.data.data || response.data
    if (data.downloadUrl) {
      window.open(data.downloadUrl, '_blank')
    }
  } catch (err) {
    console.error('Failed to download document:', err)
  }
}

async function handleRetry(doc: Document) {
  try {
    await documentsApi.reindex(doc.id)
    await loadDocuments()
  } catch (err) {
    console.error('Failed to reindex document:', err)
  }
}

function setStatusFilter(status: string) {
  statusFilter.value = status
  page.value = 1
  loading.value = true
  loadDocuments()
}

function getFileTypeInfo(fileType: string): { type: string; color: string; bg: string } {
  const type = fileType.toLowerCase()
  if (type.includes('pdf')) {
    return { type: 'PDF', color: '#EF4444', bg: 'rgba(239, 68, 68, 0.15)' }
  }
  if (type.includes('word') || type.includes('doc')) {
    return { type: 'Word', color: '#3B82F6', bg: 'rgba(59, 130, 246, 0.15)' }
  }
  if (type.includes('excel') || type.includes('sheet') || type.includes('xls')) {
    return { type: 'Excel', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.15)' }
  }
  if (type.includes('powerpoint') || type.includes('ppt')) {
    return { type: 'PPT', color: '#F97316', bg: 'rgba(249, 115, 22, 0.15)' }
  }
  if (type.includes('markdown') || type.includes('md')) {
    return { type: 'MD', color: '#64748B', bg: 'rgba(100, 116, 139, 0.15)' }
  }
  if (type.includes('text') || type.includes('txt')) {
    return { type: 'TXT', color: '#64748B', bg: 'rgba(100, 116, 139, 0.15)' }
  }
  if (type.includes('html')) {
    return { type: 'HTML', color: '#64748B', bg: 'rgba(100, 116, 139, 0.15)' }
  }
  const ext = fileType.split('.').pop()?.toUpperCase() || '文件'
  return { type: ext, color: '#64748B', bg: 'rgba(100, 116, 139, 0.15)' }
}

function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(i > 0 ? 1 : 0)) + ' ' + sizes[i]
}

function getStatusConfig(status: string): { label: string; color: string; bg: string; icon: string } {
  const configs: Record<string, { label: string; color: string; bg: string; icon: string }> = {
    indexed: { label: '已完成', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.15)', icon: 'check' },
    completed: { label: '已完成', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.15)', icon: 'check' },
    indexing: { label: '索引中', color: '#3B82F6', bg: 'rgba(59, 130, 246, 0.15)', icon: 'spinner' },
    processing: { label: '索引中', color: '#3B82F6', bg: 'rgba(59, 130, 246, 0.15)', icon: 'spinner' },
    pending: { label: '等待中', color: '#94A3B8', bg: 'rgba(100, 116, 139, 0.15)', icon: 'clock' },
    failed: { label: '失败', color: '#EF4444', bg: 'rgba(239, 68, 68, 0.15)', icon: 'x' },
  }
  return configs[status] || { label: status, color: '#94A3B8', bg: 'rgba(100, 116, 139, 0.15)', icon: 'clock' }
}

function canDownload(status: string): boolean {
  return status === 'indexed' || status === 'completed'
}

function canDelete(status: string): boolean {
  return status !== 'indexing' && status !== 'processing'
}

function canRetry(status: string): boolean {
  return status === 'failed'
}
</script>

<template>
  <AppLayout>
    <div class="header">
      <div class="header-top">
        <div class="header-info">
          <div class="header-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
            </svg>
          </div>
          <div>
            <div class="header-title">{{ knowledgeBase?.name || '文档管理' }}</div>
            <div class="header-desc">
              {{ knowledgeBase?.document_count || 0 }} 个文档 · {{ knowledgeBase?.member_count || 0 }} 位成员
            </div>
          </div>
        </div>
        <RouterLink to="/knowledge-bases" class="back-btn">
          <ArrowLeft :size="16" />
          返回知识库列表
        </RouterLink>
      </div>
    </div>

    <div class="upload-section">
      <div
        v-if="!uploadFile"
        class="upload-dropzone"
        :class="{ dragging: isDragging }"
        @dragover="handleDragOver"
        @dragleave="handleDragLeave"
        @drop="handleDrop"
      >
        <input
          type="file"
          @change="handleFileSelect"
          accept=".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.md,.txt,.html"
          class="file-input"
        />
        <Upload :size="64" class="upload-icon" />
        <div class="upload-title">拖拽文件到此处上传</div>
        <div class="upload-subtitle">或点击选择文件</div>
        <div class="upload-hint">
          <span class="format-tag">PDF</span>
          <span class="format-tag">Word</span>
          <span class="format-tag">Excel</span>
          <span class="format-tag">PPT</span>
          <span class="format-tag">MD</span>
          <span class="format-tag">TXT</span>
          <span class="format-tag">HTML</span>
        </div>
      </div>
      <div v-else class="upload-compact">
        <div class="upload-file-info">
          <FileText :size="20" class="upload-file-icon" />
          <span class="upload-file-name">{{ uploadFile.name }}</span>
        </div>
        <div class="upload-actions">
          <Button variant="outline" size="sm" @click="uploadFile = null">取消</Button>
          <Button :loading="uploading" @click="handleUpload">上传文档</Button>
        </div>
      </div>
    </div>

    <div class="toolbar">
      <div class="search">
        <Search :size="16" class="search-icon" />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索文档..."
        />
      </div>
      <div class="filter-tabs">
        <button
          v-for="tab in filterTabs"
          :key="tab.key"
          class="filter-btn"
          :class="{ active: statusFilter === tab.key }"
          @click="setStatusFilter(tab.key)"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading">加载中...</div>

    <div v-else-if="documents.length === 0" class="empty-state">
      <FileText :size="48" class="empty-icon" />
      <p class="empty-text">暂无文档</p>
      <p class="empty-desc">上传文档开始构建知识库</p>
    </div>

    <template v-else>
      <table class="doc-table">
        <thead>
          <tr>
            <th>文档名</th>
            <th>类型</th>
            <th>大小</th>
            <th>分块数</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="doc in documents" :key="doc.id">
            <td>
              <div class="doc-name-cell">
                <div
                  class="doc-file-icon"
                  :style="{
                    background: getFileTypeInfo(doc.fileType).bg,
                    color: getFileTypeInfo(doc.fileType).color
                  }"
                >
                  <FileText :size="18" />
                </div>
                <span class="doc-filename">{{ doc.fileName }}</span>
              </div>
            </td>
            <td>
              <span class="doc-type-tag">{{ getFileTypeInfo(doc.fileType).type }}</span>
            </td>
            <td class="doc-size">{{ formatFileSize(doc.fileSize) }}</td>
            <td class="doc-chunks">{{ doc.chunkCount || '-' }}</td>
            <td>
              <span
                class="doc-status-badge"
                :style="{
                  background: getStatusConfig(doc.status).bg,
                  color: getStatusConfig(doc.status).color
                }"
              >
                <Check v-if="getStatusConfig(doc.status).icon === 'check'" :size="14" />
                <Loader2 v-else-if="getStatusConfig(doc.status).icon === 'spinner'" :size="14" class="spinner" />
                <Clock v-else-if="getStatusConfig(doc.status).icon === 'clock'" :size="14" />
                <X v-else-if="getStatusConfig(doc.status).icon === 'x'" :size="14" />
                {{ getStatusConfig(doc.status).label }}
              </span>
            </td>
            <td>
              <div class="doc-actions">
                <button
                  v-if="!canRetry(doc.status)"
                  class="doc-action-btn download"
                  :disabled="!canDownload(doc.status)"
                  :style="{ opacity: canDownload(doc.status) ? 1 : 0.3 }"
                  @click="handleDownload(doc)"
                >
                  <Download :size="16" />
                </button>
                <button
                  v-if="canRetry(doc.status)"
                  class="doc-action-btn retry"
                  @click="handleRetry(doc)"
                >
                  <RotateCcw :size="16" />
                </button>
                <button
                  class="doc-action-btn delete"
                  :disabled="!canDelete(doc.status)"
                  :style="{ opacity: canDelete(doc.status) ? 1 : 0.3 }"
                  @click="handleDelete(doc.id)"
                >
                  <Trash2 :size="16" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <div class="pagination">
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
    </template>
  </AppLayout>
</template>

<style>
.header {
  padding: 16px 0;
  margin-bottom: 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: rgba(34, 197, 94, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #22C55E;
}

.header-title {
  font-size: 20px;
  font-weight: 600;
  color: #F8FAFC;
}

.header-desc {
  font-size: 13px;
  color: #64748B;
}

.back-btn {
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #94A3B8;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  text-decoration: none;
  transition: all 150ms ease;
}

.back-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.upload-section {
  margin-bottom: 32px;
}

.upload-dropzone {
  border: 2px dashed rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 200ms ease;
  background: rgba(255, 255, 255, 0.03);
  position: relative;
}

.upload-dropzone:hover,
.upload-dropzone.dragging {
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

.upload-icon {
  color: #64748B;
  margin-bottom: 16px;
  transition: color 200ms ease;
}

.upload-dropzone:hover .upload-icon {
  color: #22C55E;
}

.upload-title {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 8px;
  color: #F8FAFC;
}

.upload-subtitle {
  font-size: 14px;
  color: #64748B;
  margin-bottom: 16px;
}

.upload-hint {
  font-size: 12px;
  color: #94A3B8;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}

.format-tag {
  padding: 4px 10px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 6px;
}

.upload-compact {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}

.upload-file-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.upload-file-icon {
  color: #22C55E;
}

.upload-file-name {
  font-size: 14px;
  color: #F8FAFC;
}

.upload-actions {
  display: flex;
  gap: 12px;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 16px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.search {
  position: relative;
  flex: 1;
  max-width: 300px;
}

.search input {
  width: 100%;
  padding: 10px 12px 10px 36px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
}

.search input::placeholder {
  color: #64748B;
}

.search input:focus {
  outline: none;
  border-color: #22C55E;
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: #64748B;
}

.filter-tabs {
  display: flex;
  gap: 8px;
}

.filter-btn {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #64748B;
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
  border: none;
  transition: all 150ms ease;
}

.filter-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.filter-btn.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.doc-table {
  width: 100%;
  border-collapse: collapse;
}

.doc-table th {
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.03);
  color: #64748B;
  font-size: 13px;
  font-weight: 500;
  text-align: left;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.doc-table td {
  padding: 16px;
  color: #F8FAFC;
  font-size: 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.doc-table tr:hover td {
  background: rgba(255, 255, 255, 0.03);
}

.doc-name-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.doc-file-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.doc-filename {
  font-weight: 500;
  transition: color 200ms ease;
}

.doc-filename:hover {
  color: #22C55E;
  cursor: pointer;
}

.doc-type-tag {
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 6px;
  font-size: 12px;
  color: #94A3B8;
}

.doc-size {
  color: #94A3B8;
}

.doc-chunks {
  color: #F8FAFC;
}

.doc-status-badge {
  padding: 6px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.spinner {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.doc-actions {
  display: flex;
  gap: 8px;
}

.doc-action-btn {
  width: 32px;
  height: 32px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748B;
  cursor: pointer;
  border: none;
  transition: all 150ms ease;
}

.doc-action-btn:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.doc-action-btn:disabled {
  cursor: not-allowed;
}

.doc-action-btn.download:hover:not(:disabled) {
  color: #22C55E;
}

.doc-action-btn.delete:hover:not(:disabled) {
  color: #EF4444;
}

.doc-action-btn.retry:hover {
  color: #3B82F6;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  color: #64748B;
  font-size: 14px;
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

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 24px;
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
