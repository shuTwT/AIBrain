# Users Page Overrides

> **PROJECT:** RAG Knowledge Base
> **Page Type:** User & Team Management (Admin)
> **Last Updated:** 2026-05-28

> ⚠️ **IMPORTANT:** Rules in this file **override** the Master file (design-system/MASTER.md).
> Only deviations from the Master are documented here. For all other rules, refer to the Master.

---

## Page Purpose

用户与团队管理页面（仅管理员可访问），用于管理系统用户、团队、系统配置。

**核心功能：**
- 用户列表（搜索、筛选、启用/禁用）
- 团队管理（创建、编辑、删除、成员管理）
- 系统配置（OIDC、LLM API）

**三个标签页：**
1. 用户管理
2. 团队管理
3. 系统配置

---

## Component Specifications

### 1. Header with Tabs

```css
.admin-tabs {
  display: flex;
  gap: 4px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  padding: 4px;
}

.admin-tab {
  padding: 10px 20px;
  border-radius: 8px;
  color: #64748B;
  cursor: pointer;
}

.admin-tab.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}
```

### 2. User Table

```css
.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.user-role-badge.admin {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.user-role-badge.member {
  background: rgba(100, 116, 139, 0.15);
  color: #94A3B8;
}

.user-status-badge.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.user-status-badge.disabled {
  background: rgba(100, 116, 139, 0.15);
  color: #94A3B8;
}
```

### 3. Role Selection

```css
.user-role-option {
  flex: 1;
  padding: 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  cursor: pointer;
}

.user-role-option.selected {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}
```

### 4. Status Toggle

```css
.user-toggle-switch {
  width: 48px;
  height: 26px;
  background: rgba(100, 116, 139, 0.3);
  border-radius: 13px;
}

.user-toggle-switch.active {
  background: #22C55E;
}

.user-toggle-switch::after {
  width: 20px;
  height: 20px;
  background: white;
  border-radius: 50%;
  transition: transform 200ms ease;
}

.user-toggle-switch.active::after {
  transform: translateX(22px);
}
```

### 5. Team Card

```css
.team-card {
  background: #1E293B;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 200ms ease;
}

.team-card:hover {
  border-color: #22C55E;
  transform: translateX(4px);
}

.team-icon {
  width: 48px;
  height: 48px;
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
}
```

### 6. Settings Configuration

```css
.settings-card {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  padding: 20px;
}

.settings-secret-toggle {
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #64748B;
  cursor: pointer;
}

.settings-secret-toggle:hover {
  color: #22C55E;
}

.settings-test-btn {
  background: rgba(59, 130, 246, 0.15);
  color: #3B82F6;
}

.settings-test-result.success { color: #22C55E; }
.settings-test-result.error { color: #EF4444; }
```

---

## Role Permissions Summary

| 角色 | 用户管理 | 团队管理 | 知识库 | 文档 |
|------|----------|----------|--------|------|
| admin | ✓ 全部 | ✓ 全部 | ✓ 全部 | ✓ 全部 |
| member | - | - | ✓ 自己的 | ✓ 自己的 |

---

## Responsive Breakpoints

| 宽度 | Tabs | 搜索 | 表格 |
|------|------|------|------|
| ≥1024px | 完整 | 300px | 全部列 |
| 768-1023px | 完整 | 200px | 部分隐藏 |
| <768px | 堆叠 | 100% | 卡片替代 |

---

## Pre-Delivery Checklist

- [ ] 标签页 active 状态明显
- [ ] 角色选择卡片选中状态
- [ ] 状态开关动画流畅
- [ ] 团队卡片 hover 左移效果
- [ ] 密钥显示/隐藏切换
- [ ] 测试连接成功/失败状态
- [ ] 响应式卡片替代表格
- [ ] 键盘导航正常
