<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import { chatApi, knowledgeBasesApi } from '@/api'
import { streamChat } from '@/api/sse'
import { Send, Plus, Trash2, MessageSquare } from 'lucide-vue-next'

interface Message {
  role: 'user' | 'assistant'
  content: string
  sources?: any[]
}

interface ChatSession {
  id: string
  title: string
  created_at: string
}

const route = useRoute()
const sessionId = route.params.id as string

const knowledgeBases = ref<any[]>([])
const sessions = ref<ChatSession[]>([])
const messages = ref<Message[]>([])
const inputMessage = ref('')
const selectedKb = ref('')
const loading = ref(false)
const streaming = ref(false)
const messagesContainer = ref<HTMLElement | null>(null)

onMounted(async () => {
  await Promise.all([loadKnowledgeBases(), loadSessions()])
  if (sessionId) {
    await loadChatHistory(sessionId)
  }
})

async function loadKnowledgeBases() {
  try {
    const response = await knowledgeBasesApi.list()
    knowledgeBases.value = response.data
    if (knowledgeBases.value.length > 0) {
      selectedKb.value = knowledgeBases.value[0].id
    }
  } catch (error) {
    console.error('Failed to load knowledge bases:', error)
  }
}

async function loadSessions() {
  try {
    const response = await chatApi.list()
    sessions.value = response.data
  } catch (error) {
    console.error('Failed to load sessions:', error)
  }
}

async function loadChatHistory(id: string) {
  try {
    const response = await chatApi.get(id)
    messages.value = response.data.messages || []
  } catch (error) {
    console.error('Failed to load chat history:', error)
  }
}

async function handleSend() {
  if (!inputMessage.value.trim() || streaming.value) return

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
      sessionId || selectedKb.value,
      userMessage,
      (chunk) => {
        assistantMessage.content += chunk
        scrollToBottom()
      },
      () => {
        streaming.value = false
      },
      (error) => {
        console.error('Stream error:', error)
        assistantMessage.content = '抱歉，发生了错误，请重试。'
        streaming.value = false
      }
    )
  } catch (error) {
    console.error('Failed to send message:', error)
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
      knowledge_base_id: selectedKb.value,
      title: '新对话',
    })
    messages.value = []
    await loadSessions()
  } catch (error) {
    console.error('Failed to create chat:', error)
  }
}

async function deleteChat(id: string) {
  if (confirm('确定要删除此对话吗？')) {
    try {
      await chatApi.delete(id)
      await loadSessions()
    } catch (error) {
      console.error('Failed to delete chat:', error)
    }
  }
}
</script>

<template>
  <AppLayout>
    <div class="chat-layout">
      <aside class="chat-sidebar">
        <Button @click="createNewChat" class="new-chat-btn">
          <Plus :size="16" />
          新对话
        </Button>

        <div class="kb-selector">
          <label class="selector-label">知识库</label>
          <select v-model="selectedKb" class="selector-input">
            <option v-for="kb in knowledgeBases" :key="kb.id" :value="kb.id">
              {{ kb.name }}
            </option>
          </select>
        </div>

        <div class="sessions-list">
          <div
            v-for="session in sessions"
            :key="session.id"
            class="session-item"
            :class="{ active: session.id === sessionId }"
            @click="loadChatHistory(session.id)"
          >
            <MessageSquare :size="16" class="session-icon" />
            <span class="session-title">{{ session.title }}</span>
            <button
              class="delete-btn"
              @click.stop="deleteChat(session.id)"
            >
              <Trash2 :size="14" />
            </button>
          </div>
        </div>
      </aside>

      <div class="chat-main">
        <div ref="messagesContainer" class="messages-container">
          <div
            v-for="(msg, idx) in messages"
            :key="idx"
            :class="['message', msg.role]"
          >
            <div class="message-content">{{ msg.content }}</div>
            <div v-if="msg.sources" class="message-sources">
              <span class="sources-label">来源：</span>
              <span v-for="(src, i) in msg.sources" :key="i" class="source-tag">
                {{ src.filename }}
              </span>
            </div>
          </div>

          <div v-if="messages.length === 0" class="empty-chat">
            <MessageSquare :size="48" class="empty-icon" />
            <p class="empty-text">开始与知识库对话</p>
            <p class="empty-hint">输入问题，AI 将基于知识库内容回答</p>
          </div>
        </div>

        <div class="input-area">
          <input
            v-model="inputMessage"
            type="text"
            class="message-input"
            placeholder="输入你的问题..."
            @keyup.enter="handleSend"
            :disabled="streaming"
          />
          <Button
            @click="handleSend"
            :disabled="!inputMessage.trim() || streaming"
            :loading="streaming"
          >
            <Send :size="16" />
            发送
          </Button>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.chat-layout {
  display: flex;
  height: calc(100vh - 120px);
  gap: 24px;
}

.chat-sidebar {
  width: 280px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.new-chat-btn {
  width: 100%;
}

.kb-selector {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.selector-label {
  font-size: 12px;
  font-weight: 500;
  color: #64748B;
}

.selector-input {
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
}

.sessions-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  cursor: pointer;
  transition: all 150ms ease;
}

.session-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.session-item.active {
  background: rgba(34, 197, 94, 0.1);
  border-color: rgba(34, 197, 94, 0.3);
}

.session-icon {
  color: #64748B;
}

.session-title {
  flex: 1;
  font-size: 14px;
  color: #F8FAFC;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.delete-btn {
  padding: 4px;
  background: transparent;
  border: none;
  color: #64748B;
  cursor: pointer;
  transition: color 150ms ease;
}

.delete-btn:hover {
  color: #EF4444;
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message {
  max-width: 80%;
  padding: 16px;
  border-radius: 12px;
}

.message.user {
  align-self: flex-end;
  background: #22C55E;
  color: white;
}

.message.assistant {
  align-self: flex-start;
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.message-content {
  font-size: 14px;
  line-height: 1.6;
}

.message-sources {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.sources-label {
  font-size: 12px;
  color: #64748B;
}

.source-tag {
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  font-size: 12px;
  color: #F8FAFC;
}

.empty-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.empty-icon {
  color: #64748B;
}

.empty-text {
  font-size: 16px;
  color: #F8FAFC;
}

.empty-hint {
  font-size: 14px;
  color: #64748B;
}

.input-area {
  display: flex;
  gap: 12px;
  padding: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.message-input {
  flex: 1;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
}

.message-input:focus {
  outline: none;
  border-color: #22C55E;
}
</style>