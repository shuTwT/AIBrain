<script setup lang="ts">
import { ref } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import { Eye, EyeOff, Shield, Cpu } from 'lucide-vue-next'

const showOidcSecret = ref(false)
const showApiKey = ref(false)

const oidcForm = ref({
  issuer: '',
  clientId: '',
  clientSecret: '',
})

const llmForm = ref({
  apiBaseUrl: '',
  model: '',
  apiKey: '',
})

const saving = ref(false)
const saved = ref(false)

async function handleSave() {
  saving.value = true
  try {
    // TODO: connect to settings API when available
    await new Promise((resolve) => setTimeout(resolve, 800))
    saved.value = true
    setTimeout(() => {
      saved.value = false
    }, 3000)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <AppLayout>
    <div class="settings-page">
      <h1 class="page-title">系统配置</h1>

      <div class="settings-section">
        <div class="settings-card">
          <div class="settings-title">
            <Shield :size="18" class="settings-title-icon" />
            OIDC 配置
          </div>
          <div class="settings-row">
            <div class="settings-field">
              <label class="settings-label">Issuer</label>
              <Input
                v-model="oidcForm.issuer"
                type="text"
                placeholder="https://sso.corp.cn/auth/realms/main"
              />
            </div>
            <div class="settings-field">
              <label class="settings-label">Client ID</label>
              <Input
                v-model="oidcForm.clientId"
                type="text"
                placeholder="rag-knowledge-base"
              />
            </div>
          </div>
          <div class="settings-field">
            <label class="settings-label">Client Secret</label>
            <div class="settings-secret">
              <div class="secret-input-wrapper">
                <input
                  v-model="oidcForm.clientSecret"
                  :type="showOidcSecret ? 'text' : 'password'"
                  class="secret-input"
                  placeholder="••••••••••••••••"
                />
              </div>
              <button
                class="toggle-btn"
                @click="showOidcSecret = !showOidcSecret"
              >
                <Eye v-if="!showOidcSecret" :size="16" />
                <EyeOff v-else :size="16" />
                <span>{{ showOidcSecret ? '隐藏' : '显示' }}</span>
              </button>
            </div>
          </div>
        </div>

        <div class="settings-card">
          <div class="settings-title">
            <Cpu :size="18" class="settings-title-icon" />
            LLM API 配置
          </div>
          <div class="settings-row">
            <div class="settings-field">
              <label class="settings-label">API Base URL</label>
              <Input
                v-model="llmForm.apiBaseUrl"
                type="text"
                placeholder="https://api.openai.com/v1"
              />
            </div>
            <div class="settings-field">
              <label class="settings-label">Model</label>
              <Input
                v-model="llmForm.model"
                type="text"
                placeholder="gpt-4"
              />
            </div>
          </div>
          <div class="settings-field">
            <label class="settings-label">API Key</label>
            <div class="settings-secret">
              <div class="secret-input-wrapper">
                <input
                  v-model="llmForm.apiKey"
                  :type="showApiKey ? 'text' : 'password'"
                  class="secret-input"
                  placeholder="sk-••••••••••••••••"
                />
              </div>
              <button
                class="toggle-btn"
                @click="showApiKey = !showApiKey"
              >
                <Eye v-if="!showApiKey" :size="16" />
                <EyeOff v-else :size="16" />
                <span>{{ showApiKey ? '隐藏' : '显示' }}</span>
              </button>
            </div>
          </div>
          <div class="settings-actions">
            <Button
              :loading="saving"
              class="save-btn"
              @click="handleSave"
            >
              {{ saved ? '已保存' : '保存配置' }}
            </Button>
            <span v-if="saved" class="saved-hint">配置已保存</span>
          </div>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<style>
.settings-page {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #F8FAFC;
  text-align: center;
}

.settings-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 800px;
  margin: 0 auto;
}

.settings-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 24px;
}

.settings-title {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.settings-title-icon {
  color: #22C55E;
}

.settings-row {
  display: flex;
  gap: 16px;
}

.settings-row .settings-field {
  flex: 1;
}

.settings-field {
  margin-bottom: 16px;
}

.settings-label {
  display: block;
  font-size: 13px;
  color: #64748B;
  margin-bottom: 8px;
}

.settings-secret {
  display: flex;
  gap: 8px;
  align-items: center;
}

.secret-input-wrapper {
  flex: 1;
}

.secret-input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
  font-family: monospace;
  letter-spacing: 2px;
  box-sizing: border-box;
}

.secret-input::placeholder {
  color: #64748B;
  letter-spacing: 0;
}

.secret-input:focus {
  outline: none;
  border-color: #22C55E;
}

.toggle-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #64748B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  white-space: nowrap;
  transition: all 150ms ease;
}

.toggle-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.settings-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.save-btn {
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  font-weight: 600;
  border: none;
  border-radius: 10px;
  padding: 12px 24px;
  font-size: 14px;
  transition: all 150ms ease;
}

.save-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.saved-hint {
  font-size: 13px;
  color: #22C55E;
}
</style>
