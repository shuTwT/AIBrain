<script setup lang="ts">
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { chatApi, knowledgeBasesApi } from '@/api'
import { streamChat } from '@/api/sse'
import type { Message, ChatSession, KnowledgeBase, SourceReference } from '@/types'
import { Search, Plus, MessageSquare, Send, X, ChevronDown, ChevronRight, Bot, FileText } from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()

const sessionId = computed(() => route.params.id as string | undefined)

const knowledgeBases = ref<KnowledgeBase[]>([])
const sessions = ref<ChatSession[]>([])
const messages = ref<Message[]>([])
const inputMessage = ref('')
const selectedKbIds = ref<string[]>([])
const streaming = ref(false)
const messagesContainer = ref<HTMLElement | null>(null)
const currentSession = ref<ChatSession | null>(null)
const searchQuery = ref('')
const showKbPicker = ref(false)
const expandedSources = ref<Record<number, boolean>>({})

onMounted(async () => {
  await Promise.all([loadKnowledgeBases(), loadSessions()])
  if (sessionId.value) {
    await loadChatHistory(sessionId.value)
  }
})

watch(sessionId, (newId) => {
  if (newId) {
    loadChatHistory(newId)
  }
})

async function loadKnowledgeBases() {
  try {
    const response = await knowledgeBasesApi.list(1, 100)
    knowledgeBases.value = response.data.data?.items || response.data.data || []
  } catch (err) {
    console.error('Failed to load knowledge bases:', err)
  }
}

async function loadSessions() {
  try {
    const response = await chatApi.list()
    sessions.value = response.data.data?.items || response.data.data || []
  } catch (err) {
    console.error('Failed to load sessions:', err)
  }
}

async function loadChatHistory(id: string) {
  try {
    const response = await chatApi.get(id)
    const data = response.data.data || response.data
    currentSession.value = data.session || data
    messages.value = data.messages || []
    selectedKbIds.value = currentSession.value?.knowledgeBaseIds || []
    await nextTick()
    scrollToBottom()
  } catch (err) {
    console.error('Failed to load chat history:', err)
  }
}

async function handleSend() {
  if (!inputMessage.value.trim() || streaming.value) return
  if (!currentSession.value) {
    await createNewChat()
    if (!currentSession.value) return
  }

  const userMessage = inputMessage.value.trim()
  inputMessage.value = ''

  messages.value.push({ role: 'user', content: userMessage })

  streaming.value = true
  const assistantMessage: Message = { role: 'assistant', content: '' }
  messages.value.push(assistantMessage)

  await nextTick()
  scrollToBottom()

  try {
    await streamChat(
      currentSession.value.id,
      userMessage,
      (chunk: string) => {
        assistantMessage.content += chunk
        scrollToBottom()
      },
      (sources?: SourceReference[]) => {
        streaming.value = false
        if (sources && sources.length > 0) {
          assistantMessage.sources = sources
        }
      },
      (err: Error) => {
        console.error('Stream error:', err)
        assistantMessage.content = '抱歉，发生了错误，请重试。'
        streaming.value = false
      },
    )
  } catch (err) {
    console.error('Failed to send message:', err)
    assistantMessage.content = '抱歉，发生了错误，请重试。'
    streaming.value = false
  }
}

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

async function createNewChat() {
  try {
    const response = await chatApi.create({
      knowledge_base_ids: selectedKbIds.value.length > 0 ? selectedKbIds.value : undefined,
      title: '新对话',
    })
    const newSession = response.data.data || response.data
    currentSession.value = newSession
    messages.value = []
    router.push(`/chat/${newSession.id}`)
    await loadSessions()
  } catch (err) {
    console.error('Failed to create chat:', err)
  }
}

async function deleteChat(id: string, event: Event) {
  event.stopPropagation()
  if (confirm('确定要删除此对话吗？')) {
    try {
      await chatApi.delete(id)
      if (currentSession.value?.id === id) {
        currentSession.value = null
        messages.value = []
        router.push('/chat')
      }
      await loadSessions()
    } catch (err) {
      console.error('Failed to delete chat:', err)
    }
  }
}

function selectSession(session: ChatSession) {
  router.push(`/chat/${session.id}`)
}

function toggleKbPicker() {
  showKbPicker.value = !showKbPicker.value
}

function addKb(kb: KnowledgeBase) {
  if (!selectedKbIds.value.includes(kb.id)) {
    selectedKbIds.value.push(kb.id)
  }
  showKbPicker.value = false
}

function removeKb(kbId: string) {
  selectedKbIds.value = selectedKbIds.value.filter(id => id !== kbId)
}

function getKbName(kbId: string): string {
  const kb = knowledgeBases.value.find(k => k.id === kbId)
  return kb?.name || kbId
}

function toggleSources(messageIndex: number) {
  expandedSources.value[messageIndex] = !expandedSources.value[messageIndex]
}

function groupSessionsByDate(sessionList: ChatSession[]): { label: string; sessions: ChatSession[] }[] {
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const yesterday = new Date(today.getTime() - 24 * 60 * 60 * 1000)
  const weekAgo = new Date(today.getTime() - 7 * 24 * 60 * 60 * 1000)

  const groups: { label: string; sessions: ChatSession[] }[] = [
    { label: '今天', sessions: [] },
    { label: '昨天', sessions: [] },
    { label: '本周', sessions: [] },
    { label: '更早', sessions: [] },
  ]

  sessionList.forEach(session => {
    const sessionDate = new Date(session.createdAt)
    if (sessionDate >= today) {
      groups[0].sessions.push(session)
    } else if (sessionDate >= yesterday) {
      groups[1].sessions.push(session)
    } else if (sessionDate >= weekAgo) {
      groups[2].sessions.push(session)
    } else {
      groups[3].sessions.push(session)
    }
  })

  return groups.filter(g => g.sessions.length > 0)
}

const filteredSessions = computed(() => {
  if (!searchQuery.value.trim()) return sessions.value
  const query = searchQuery.value.toLowerCase()
  return sessions.value.filter(s => s.title?.toLowerCase().includes(query))
})

const groupedSessions = computed(() => groupSessionsByDate(filteredSessions.value))

function formatTime(dateStr: string): string {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const hours = Math.floor(diff / (1000 * 60 * 60))
  
  if (hours < 1) return '刚刚'
  if (hours < 24) return `${hours}小时前`
  
  const days = Math.floor(hours / 24)
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    handleSend()
  }
}

const availableKbsToAdd = computed(() => {
  return knowledgeBases.value.filter(kb => !selectedKbIds.value.includes(kb.id))
})
</script>

<template>
  <AppLayout>
    <div class="chat-layout">
      <!-- Sidebar -->
      <aside class="chat-sidebar">
        <div class="sidebar-header">
          <div class="logo">RAG KB</div>
          <div class="sidebar-search">
            <Search :size="16" class="search-icon" />
            <input
              v-model="searchQuery"
              type="text"
              placeholder="搜索对话..."
            />
          </div>
        </div>

        <button class="new-chat-btn" @click="createNewChat">
          <Plus :size="16" />
          新对话
        </button>

        <div class="conversation-list">
          <div
            v-for="group in groupedSessions"
            :key="group.label"
            class="conversation-group"
          >
            <div class="conversation-group-title">{{ group.label }}</div>
            <div
              v-for="session in group.sessions"
              :key="session.id"
              class="conversation-item"
              :class="{ active: session.id === currentSession?.id }"
              @click="selectSession(session)"
            >
              <MessageSquare :size="16" class="conversation-icon" />
              <span class="conversation-title">{{ session.title || '新对话' }}</span>
              <span class="conversation-time">{{ formatTime(session.createdAt) }}</span>
              <button class="conversation-delete" @click="deleteChat(session.id, $event)">
                <X :size="14" />
              </button>
            </div>
          </div>

          <div v-if="groupedSessions.length === 0 && searchQuery" class="no-results">
            未找到匹配的对话
          </div>
        </div>
      </aside>

      <!-- Main Area -->
      <main class="chat-main">
        <!-- KB Selector Bar -->
        <div class="kb-selector">
          <span class="kb-selector-label">选择知识库</span>
          <div class="kb-selected-tags">
            <span
              v-for="kbId in selectedKbIds"
              :key="kbId"
              class="kb-tag"
            >
              {{ getKbName(kbId) }}
              <button class="kb-tag-remove" @click="removeKb(kbId)">
                <X :size="14" />
              </button>
            </span>
          </div>
          <div class="kb-picker-wrapper">
            <button class="kb-add-btn" @click="toggleKbPicker">
              <Plus :size="14" />
              添加知识库
            </button>
            <div v-if="showKbPicker" class="kb-picker-dropdown">
              <div
                v-for="kb in availableKbsToAdd"
                :key="kb.id"
                class="kb-picker-item"
                @click="addKb(kb)"
              >
                {{ kb.name }}
              </div>
              <div v-if="availableKbsToAdd.length === 0" class="kb-picker-empty">
                暂无可添加的知识库
              </div>
            </div>
          </div>
        </div>

        <!-- Message Area -->
        <div ref="messagesContainer" class="message-area">
          <!-- Empty State -->
          <div v-if="messages.length === 0" class="empty-state">
            <MessageSquare :size="48" class="empty-icon" />
            <p class="empty-title">开始与知识库对话</p>
            <p class="empty-hint">输入问题，AI 将基于知识库内容回答</p>
          </div>

          <!-- Messages -->
          <template v-else>
            <div
              v-for="(msg, idx) in messages"
              :key="idx"
              :class="['message-wrapper', msg.role]"
            >
              <!-- User Message -->
              <div v-if="msg.role === 'user'" class="message-user-content">
                {{ msg.content }}
              </div>

              <!-- Assistant Message -->
              <div v-else class="message-assistant-wrapper">
                <div class="message-avatar">
                  <Bot :size="20" />
                </div>
                <div class="message-assistant-content">
                  <div class="message-text" v-html="formatContent(msg.content)"></div>
                  <span v-if="streaming && idx === messages.length - 1" class="streaming-cursor"></span>

                  <!-- Sources Section -->
                  <div
                    v-if="msg.sources && msg.sources.length > 0 && !streaming"
                    class="sources-section"
                  >
                    <div
                      class="sources-header"
                      @click="toggleSources(idx)"
                    >
                      <FileText :size="14" />
                      参考来源
                      <span class="sources-count">{{ msg.sources.length }}</span>
                      <ChevronDown
                        v-if="expandedSources[idx]"
                        :size="14"
                        class="sources-chevron"
                      />
                      <ChevronRight
                        v-else
                        :size="14"
                        class="sources-chevron"
                      />
                    </div>
                    <div v-if="expandedSources[idx]" class="sources-list">
                      <div
                        v-for="(source, sIdx) in msg.sources"
                        :key="sIdx"
                        class="source-card"
                      >
                        <div class="source-name">{{ source.filename }}</div>
                        <div v-if="source.preview" class="source-preview">
                          {{ source.preview.slice(0, 200) }}{{ source.preview.length > 200 ? '...' : '' }}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </template>
        </div>

        <!-- Input Area -->
        <div class="input-area">
          <div class="input-container">
            <textarea
              v-model="inputMessage"
              class="input-textarea"
              placeholder="输入你的问题..."
              :disabled="streaming"
              rows="1"
              @keydown="handleKeydown"
            ></textarea>
            <button
              class="input-send-btn"
              :disabled="!inputMessage.trim() || streaming"
              @click="handleSend"
            >
              <Send v-if="!streaming" :size="20" />
              <span v-else class="loading-spinner"></span>
            </button>
          </div>
          <div class="input-hint">
            <span class="input-hint-key"><kbd>Enter</kbd> 发送，<kbd>Shift+Enter</kbd> 换行</span>
            <span>支持追问</span>
          </div>
        </div>
      </main>
    </div>
  </AppLayout>
</template>

<script lang="ts">
function formatContent(content: string): string {
  if (!content) return ''
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
}
</script>

<style>
.chat-layout {
  display: flex;
  height: calc(100vh - 64px);
  background: #0F172A;
}

/* Sidebar */
.chat-sidebar {
  width: 280px;
  background: #0F172A;
  border-right: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo {
  font-size: 18px;
  font-weight: 700;
  color: #22C55E;
  margin-bottom: 16px;
}

.sidebar-search {
  position: relative;
}

.sidebar-search input {
  width: 100%;
  padding: 10px 12px 10px 36px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
  outline: none;
}

.sidebar-search input::placeholder {
  color: #64748B;
}

.sidebar-search input:focus {
  border-color: rgba(34, 197, 94, 0.5);
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: #64748B;
}

.new-chat-btn {
  margin: 12px 16px;
  padding: 12px 16px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  font-weight: 600;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 14px;
  transition: all 200ms ease;
}

.new-chat-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.conversation-group {
  margin-bottom: 16px;
}

.conversation-group-title {
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 500;
  color: #64748B;
  text-transform: uppercase;
}

.conversation-item {
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 12px;
  transition: all 200ms ease;
  position: relative;
}

.conversation-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.conversation-item.active {
  background: rgba(34, 197, 94, 0.1);
  border-left: 2px solid #22C55E;
}

.conversation-icon {
  color: #64748B;
  flex-shrink: 0;
}

.conversation-title {
  flex: 1;
  font-size: 14px;
  color: #F8FAFC;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.conversation-time {
  font-size: 12px;
  color: #64748B;
  flex-shrink: 0;
}

.conversation-delete {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  padding: 4px;
  background: transparent;
  border: none;
  color: #64748B;
  cursor: pointer;
  opacity: 0;
  transition: all 150ms ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.conversation-item:hover .conversation-delete {
  opacity: 1;
}

.conversation-delete:hover {
  color: #EF4444;
}

.no-results {
  padding: 24px 16px;
  text-align: center;
  color: #64748B;
  font-size: 14px;
}

/* Main Area */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #0F172A;
}

/* KB Selector */
.kb-selector {
  padding: 16px 24px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.kb-selector-label {
  font-size: 12px;
  color: #64748B;
  flex-shrink: 0;
}

.kb-selected-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.kb-tag {
  padding: 4px 12px;
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
  font-size: 12px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.kb-tag-remove {
  background: transparent;
  border: none;
  color: #22C55E;
  cursor: pointer;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 150ms ease;
}

.kb-tag-remove:hover {
  color: #EF4444;
}

.kb-picker-wrapper {
  position: relative;
}

.kb-add-btn {
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 13px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 150ms ease;
}

.kb-add-btn:hover {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

.kb-picker-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  min-width: 200px;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  z-index: 100;
  max-height: 240px;
  overflow-y: auto;
}

.kb-picker-item {
  padding: 12px 16px;
  font-size: 14px;
  color: #F8FAFC;
  cursor: pointer;
  transition: all 150ms ease;
}

.kb-picker-item:hover {
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
}

.kb-picker-empty {
  padding: 16px;
  font-size: 14px;
  color: #64748B;
  text-align: center;
}

/* Message Area */
.message-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
}

.empty-icon {
  color: #64748B;
  opacity: 0.5;
}

.empty-title {
  font-size: 18px;
  font-weight: 500;
  color: #F8FAFC;
}

.empty-hint {
  font-size: 14px;
  color: #64748B;
}

.message-wrapper {
  display: flex;
  width: 100%;
}

.message-wrapper.user {
  justify-content: flex-end;
}

.message-wrapper.assistant {
  justify-content: flex-start;
}

.message-user-content {
  max-width: 70%;
  padding: 16px 20px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  border-radius: 16px 16px 4px 16px;
  font-size: 15px;
  line-height: 1.6;
}

.message-assistant-wrapper {
  display: flex;
  gap: 12px;
  max-width: 85%;
}

.message-avatar {
  width: 36px;
  height: 36px;
  background: rgba(34, 197, 94, 0.1);
  border: 2px solid #22C55E;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #22C55E;
  flex-shrink: 0;
}

.message-assistant-content {
  flex: 1;
  padding: 16px 20px;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px 16px 16px 4px;
  font-size: 15px;
  line-height: 1.7;
  color: #F8FAFC;
}

.message-text {
  white-space: pre-wrap;
  word-break: break-word;
}

.message-text strong {
  font-weight: 600;
  color: #22C55E;
}

.streaming-cursor {
  display: inline-block;
  width: 8px;
  height: 18px;
  background: #22C55E;
  margin-left: 2px;
  vertical-align: text-bottom;
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

/* Sources Section */
.sources-section {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.sources-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #64748B;
  cursor: pointer;
  margin-bottom: 12px;
  transition: color 150ms ease;
}

.sources-header:hover {
  color: #94A3B8;
}

.sources-count {
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

.sources-chevron {
  margin-left: auto;
}

.sources-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.source-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 12px 16px;
  cursor: pointer;
  transition: all 200ms ease;
}

.source-card:hover {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

.source-name {
  font-size: 13px;
  font-weight: 500;
  color: #F8FAFC;
  margin-bottom: 4px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.source-name::before {
  content: '';
  display: inline-block;
  width: 16px;
  height: 16px;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2322C55E' stroke-width='2'%3E%3Cpath d='M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z'/%3E%3Cpolyline points='14 2 14 8 20 8'/%3E%3C/svg%3E");
  background-size: contain;
  flex-shrink: 0;
}

.source-preview {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Input Area */
.input-area {
  padding: 16px 24px 24px;
  background: linear-gradient(to top, #0F172A 0%, transparent 100%);
}

.input-container {
  position: relative;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  transition: border-color 200ms ease;
}

.input-container:focus-within {
  border-color: #22C55E;
}

.input-textarea {
  width: 100%;
  min-height: 52px;
  max-height: 200px;
  padding: 14px 60px 14px 20px;
  background: transparent;
  border: none;
  color: #F8FAFC;
  font-size: 15px;
  font-family: inherit;
  resize: none;
  outline: none;
  line-height: 1.5;
}

.input-textarea::placeholder {
  color: #64748B;
}

.input-textarea:disabled {
  opacity: 0.5;
}

.input-send-btn {
  position: absolute;
  right: 12px;
  bottom: 12px;
  width: 40px;
  height: 40px;
  background: #22C55E;
  border-radius: 10px;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #0F172A;
  cursor: pointer;
  transition: all 200ms ease;
}

.input-send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.input-send-btn:disabled {
  background: #334155;
  color: #64748B;
  cursor: not-allowed;
}

.loading-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid #0F172A;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.input-hint {
  display: flex;
  justify-content: space-between;
  padding: 8px 16px 0;
  font-size: 12px;
  color: #64748B;
}

.input-hint-key kbd {
  padding: 2px 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  font-family: inherit;
  font-size: 11px;
}

/* Responsive */
@media (max-width: 768px) {
  .chat-sidebar {
    display: none;
  }

  .message-user-content {
    max-width: 85%;
  }

  .message-assistant-wrapper {
    max-width: 95%;
  }
}
</style>
