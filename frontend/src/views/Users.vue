<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import { usersApi } from '@/api'
import type { User } from '@/types'
import { Search, Users as UsersIcon, ChevronLeft, ChevronRight } from 'lucide-vue-next'

const users = ref<User[]>([])
const loading = ref(true)
const searchQuery = ref('')
const statusFilter = ref<string>('')
const showModal = ref(false)
const editingUser = ref<User | null>(null)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const form = ref({
  displayName: '',
  systemRole: 'member' as 'admin' | 'member',
  status: 'active' as 'active' | 'disabled',
})

onMounted(async () => {
  await loadUsers()
})

async function loadUsers() {
  try {
    loading.value = true
    const response = await usersApi.list(page.value, pageSize.value, statusFilter.value || undefined, searchQuery.value || undefined)
    const data = response.data.data || response.data
    users.value = (data.items || data) as User[]
    total.value = data.total || 0
  } catch (err) {
    console.error('Failed to load users:', err)
  } finally {
    loading.value = false
  }
}

function goToPage(p: number) {
  page.value = p
  loadUsers()
}

function setStatusFilter(status: string) {
  statusFilter.value = status
  page.value = 1
  loadUsers()
}

function handleSearch() {
  page.value = 1
  loadUsers()
}

function openEditModal(user: User) {
  editingUser.value = user
  form.value = {
    displayName: user.displayName || '',
    systemRole: user.systemRole,
    status: user.status,
  }
  showModal.value = true
}

async function handleSubmit() {
  if (!editingUser.value) return
  try {
    await usersApi.update(editingUser.value.id, form.value)
    showModal.value = false
    await loadUsers()
  } catch (err) {
    console.error('Failed to update user:', err)
  }
}

function formatRelativeTime(dateStr: string): string {
  const date = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffSec = Math.floor(diffMs / 1000)
  const diffMin = Math.floor(diffSec / 60)
  const diffHour = Math.floor(diffMin / 60)
  const diffDay = Math.floor(diffHour / 24)

  if (diffSec < 60) {
    return '刚刚'
  } else if (diffMin < 60) {
    return `${diffMin} 分钟前`
  } else if (diffHour < 24) {
    return `${diffHour} 小时前`
  } else if (diffDay === 1) {
    return '昨天'
  } else if (diffDay < 7) {
    return `${diffDay} 天前`
  } else {
    return date.toISOString().split('T')[0]
  }
}

function getDisplayName(user: User): string {
  return user.displayName || user.username
}

function getAvatarChar(user: User): string {
  const name = getDisplayName(user)
  return name.charAt(0).toUpperCase()
}

function getRoleLabel(role: string): string {
  return role === 'admin' ? '管理员' : '成员'
}

function getStatusLabel(status: string): string {
  return status === 'active' ? '活跃' : '已禁用'
}
</script>

<template>
  <AppLayout>
    <div class="users-page">
      <h1 class="page-title">用户管理</h1>

      <div class="toolbar">
        <div class="search">
          <Search :size="16" class="search-icon" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="搜索用户..."
            @keyup.enter="handleSearch"
          />
        </div>
        <div class="filter-tabs">
          <button
            class="filter-btn"
            :class="{ active: statusFilter === '' }"
            @click="setStatusFilter('')"
          >
            全部
          </button>
          <button
            class="filter-btn"
            :class="{ active: statusFilter === 'active' }"
            @click="setStatusFilter('active')"
          >
            活跃
          </button>
          <button
            class="filter-btn"
            :class="{ active: statusFilter === 'disabled' }"
            @click="setStatusFilter('disabled')"
          >
            已禁用
          </button>
        </div>
      </div>

      <div v-if="loading" class="loading">加载中...</div>

      <div v-else-if="users.length === 0" class="empty-state">
        <UsersIcon :size="48" class="empty-icon" />
        <p class="empty-text">暂无用户</p>
      </div>

      <table v-else class="user-table">
        <thead>
          <tr>
            <th>用户</th>
            <th>邮箱</th>
            <th>角色</th>
            <th>状态</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>
              <div class="user-info-cell">
                <div class="user-avatar">{{ getAvatarChar(user) }}</div>
                <span class="user-name">{{ getDisplayName(user) }}</span>
              </div>
            </td>
            <td class="user-email">{{ user.email || '-' }}</td>
            <td>
              <span class="user-role-badge" :class="user.systemRole">
                {{ getRoleLabel(user.systemRole) }}
              </span>
            </td>
            <td>
              <span class="user-status-badge" :class="user.status">
                <span class="status-dot"></span>
                {{ getStatusLabel(user.status) }}
              </span>
            </td>
            <td class="user-date">{{ formatRelativeTime(user.createdAt) }}</td>
            <td>
              <button class="edit-btn" @click="openEditModal(user)">编辑</button>
            </td>
          </tr>
        </tbody>
      </table>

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
          <h3 class="modal-title">编辑用户</h3>
          <form @submit.prevent="handleSubmit" class="modal-form">
            <div class="form-group">
              <label class="form-label">显示名称</label>
              <Input
                v-model="form.displayName"
                type="text"
                placeholder="输入显示名称"
              />
            </div>
            <div class="form-group">
              <label class="form-label">角色</label>
              <select v-model="form.systemRole" class="form-select">
                <option value="admin">管理员</option>
                <option value="member">成员</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">状态</label>
              <select v-model="form.status" class="form-select">
                <option value="active">活跃</option>
                <option value="disabled">已禁用</option>
              </select>
            </div>
            <div class="modal-actions">
              <Button variant="outline" @click="showModal = false">取消</Button>
              <Button type="submit">保存</Button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<style>
.users-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #F8FAFC;
  text-align: center;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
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

.filter-btn.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  color: #64748B;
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

.user-table {
  width: 100%;
  border-collapse: collapse;
}

.user-table th {
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.03);
  color: #64748B;
  font-size: 13px;
  font-weight: 500;
  text-align: left;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.user-table td {
  padding: 16px;
  color: #F8FAFC;
  font-size: 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.user-table tr:hover td {
  background: rgba(255, 255, 255, 0.03);
}

.user-info-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: rgba(34, 197, 94, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #22C55E;
  font-weight: 600;
  font-size: 14px;
}

.user-name {
  font-weight: 500;
}

.user-email {
  color: #94A3B8;
}

.user-role-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.user-role-badge.admin {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.user-role-badge.member {
  background: rgba(100, 116, 139, 0.15);
  color: #94A3B8;
}

.user-status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.user-status-badge.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.user-status-badge.disabled {
  background: rgba(100, 116, 139, 0.15);
  color: #94A3B8;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
}

.user-date {
  color: #94A3B8;
}

.edit-btn {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #94A3B8;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  border: none;
  transition: all 150ms ease;
}

.edit-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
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

.form-select {
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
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
</style>