<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  LayoutDashboard,
  Database,
  MessageSquare,
  Users,
  Building2,
  Settings as SettingsIcon,
  LogOut,
} from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const navItems = [
  { path: '/', name: '数据概览', icon: LayoutDashboard },
  { path: '/knowledge-bases', name: '知识库', icon: Database },
  { path: '/chat', name: '智能问答', icon: MessageSquare },
]

const adminNavItems = [
  { path: '/users', name: '用户管理', icon: Users },
  { path: '/teams', name: '团队管理', icon: Building2 },
  { path: '/settings', name: '系统配置', icon: SettingsIcon },
]

const isAdmin = computed(() => localStorage.getItem('userRole') === 'admin')

function isActive(path: string) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <aside class="sidebar">
    <div class="logo">
      <span class="logo-text">RAG 知识库</span>
    </div>

    <nav class="nav-menu">
      <RouterLink
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        :class="['nav-item', { active: isActive(item.path) }]"
      >
        <component :is="item.icon" class="nav-icon" :size="20" />
        <span>{{ item.name }}</span>
      </RouterLink>

      <div v-if="isAdmin" class="nav-divider">
        <span class="divider-text">管理</span>
      </div>

      <RouterLink
        v-for="item in adminNavItems"
        :key="item.path"
        v-if="isAdmin"
        :to="item.path"
        :class="['nav-item', { active: isActive(item.path) }]"
      >
        <component :is="item.icon" class="nav-icon" :size="20" />
        <span>{{ item.name }}</span>
      </RouterLink>
    </nav>

    <div class="sidebar-footer">
      <button class="logout-btn" @click="handleLogout">
        <LogOut :size="20" />
        <span>退出登录</span>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  width: 240px;
  height: 100vh;
  background: #0F172A;
  border-right: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-direction: column;
}

.logo {
  padding: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  color: #22C55E;
}

.nav-menu {
  flex: 1;
  padding: 20px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  color: #64748B;
  text-decoration: none;
  font-size: 14px;
  transition: all 150ms ease;
  cursor: pointer;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #F8FAFC;
}

.nav-item.active {
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
  border-right: 2px solid #22C55E;
}

.nav-icon {
  flex-shrink: 0;
}

.nav-divider {
  padding: 16px 20px 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  margin-top: 8px;
}

.divider-text {
  font-size: 12px;
  color: #64748B;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  width: 100%;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #64748B;
  font-size: 14px;
  cursor: pointer;
  transition: all 150ms ease;
  border-radius: 8px;
}

.logout-btn:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #F8FAFC;
  border-color: rgba(255, 255, 255, 0.2);
}
</style>