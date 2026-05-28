<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/api'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  if (!username.value || !password.value) {
    error.value = '请输入用户名和密码'
    return
  }

  loading.value = true
  error.value = ''

  try {
    const response = await api.post('/auth/login', {
      username: username.value,
      password: password.value,
    })

    authStore.setToken(response.data.access_token)
    authStore.setUser(response.data.user)

    const redirect = router.currentRoute.value.query.redirect as string
    router.push(redirect || '/')
  } catch (err: any) {
    error.value = err.response?.data?.detail || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}

function handleOIDCLogin() {
  const oidcUrl = import.meta.env.VITE_OIDC_URL || 'http://localhost:8000/api/v1/auth/oidc'
  window.location.href = oidcUrl
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <h1 class="login-title">RAG 知识库</h1>
      <p class="login-subtitle">企业内部知识库智能问答系统</p>

      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <label class="form-label">用户名</label>
          <Input
            v-model="username"
            type="text"
            placeholder="请输入用户名"
          />
        </div>

        <div class="form-group">
          <label class="form-label">密码</label>
          <Input
            v-model="password"
            type="password"
            placeholder="请输入密码"
          />
        </div>

        <p v-if="error" class="error-message">{{ error }}</p>

        <Button type="submit" :loading="loading" class="login-btn">
          登录
        </Button>
      </form>

      <div class="divider">
        <span>或</span>
      </div>

      <Button variant="outline" @click="handleOIDCLogin" class="oidc-btn">
        使用 SSO 登录
      </Button>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0F172A;
}

.login-card {
  width: 400px;
  max-width: 90%;
  padding: 48px;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
}

.login-title {
  font-size: 24px;
  font-weight: 700;
  color: #22C55E;
  text-align: center;
  margin-bottom: 8px;
}

.login-subtitle {
  font-size: 14px;
  color: #64748B;
  text-align: center;
  margin-bottom: 32px;
}

.login-form {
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

.error-message {
  font-size: 14px;
  color: #EF4444;
}

.login-btn {
  width: 100%;
}

.divider {
  display: flex;
  align-items: center;
  gap: 16px;
  margin: 24px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: rgba(255, 255, 255, 0.1);
}

.divider span {
  font-size: 12px;
  color: #64748B;
}

.oidc-btn {
  width: 100%;
}
</style>