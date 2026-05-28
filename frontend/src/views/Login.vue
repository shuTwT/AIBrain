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
    const response = await api.post('/auth/login/local', {
      username: username.value,
      password: password.value,
    })

    const { access_token, user } = response.data.data
    authStore.setToken(access_token)
    authStore.setUser(user)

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
  <div class="flex min-h-screen items-center justify-center bg-background px-4">
    <div
      class="w-[420px] max-w-full rounded-2xl border border-border bg-card px-10 py-12 shadow-card"
    >
      <div class="mb-10 text-center">
        <h1 class="text-2xl font-bold text-primary">RAG 知识库</h1>
        <p class="mt-2 text-sm text-muted-foreground">
          企业内部知识库智能问答系统
        </p>
      </div>

      <form class="flex flex-col gap-5" @submit.prevent="handleLogin">
        <div class="flex flex-col gap-2">
          <label class="text-sm font-medium text-foreground" for="username">
            用户名
          </label>
          <Input
            id="username"
            v-model="username"
            type="text"
            placeholder="请输入用户名"
            class="h-11"
          />
        </div>

        <div class="flex flex-col gap-2">
          <label class="text-sm font-medium text-foreground" for="password">
            密码
          </label>
          <Input
            id="password"
            v-model="password"
            type="password"
            placeholder="请输入密码"
            class="h-11"
          />
        </div>

        <p
          v-if="error"
          class="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-2.5 text-sm text-destructive"
        >
          {{ error }}
        </p>

        <Button
          type="submit"
          :loading="loading"
          :disabled="loading"
          class="mt-1 w-full"
          size="lg"
        >
          登录
        </Button>
      </form>

      <div class="my-7 flex items-center gap-4">
        <div class="h-px flex-1 bg-border" />
        <span class="shrink-0 text-xs text-muted-foreground">或</span>
        <div class="h-px flex-1 bg-border" />
      </div>

      <Button
        variant="outline"
        class="w-full"
        size="lg"
        @click="handleOIDCLogin"
      >
        使用 SSO 登录
      </Button>
    </div>
  </div>
</template>
