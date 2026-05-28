# Knowledge Bases Page Overrides

> **PROJECT:** RAG Knowledge Base
> **Page Type:** Knowledge Base Management (CRUD + Members)
> **Last Updated:** 2026-05-28

> ⚠️ **IMPORTANT:** Rules in this file **override** the Master file (`design-system/MASTER.md`).
> Only deviations from the Master are documented here. For all other rules, refer to the Master.

---

## Page Purpose

知识库管理页面，用于创建、编辑、归档知识库，管理知识库成员，配置分块/检索参数，以及重新索引。

**核心功能：**
- 知识库列表（卡片/表格视图）
- 创建/编辑知识库（名称、描述、Embedding 模型、分块/检索参数）
- 成员管理（添加/移除成员、设置角色）
- 归档/删除知识库
- 重新索引

**权限模型：**
- admin: 全部操作 + 成员管理
- editor: 编辑知识库信息 + 上传文档
- viewer: 仅查看和问答

---

## Layout Structure

```
┌─────────────────────────────────────────────────────────────────────┐
│  Header: 知识库管理 + 搜索 + 创建按钮                                 │
│  ┌────────────────────────────────────────────────────────────────┐│
│  │ 🔍 搜索知识库...                          [表格视图] [卡片视图] ││
│  │                                           [+ 创建知识库]       ││
│  └────────────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────────────┤
│  知识库列表 (卡片视图)                                               │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐│
│  │ 📚 知识库 A   │ │ 📚 知识库 B   │ │ 📚 知识库 C   │ │ 📚 知识库 D││
│  │ 产品文档      │ │ 技术手册      │ │ 常见问题      │ │ 员工手册   ││
│  │              │ │              │ │              │ │            ││
│  │ 文档: 128    │ │ 文档: 45     │ │ 文档: 32     │ │ 文档: 8    ││
│  │ 成员: 12     │ │ 成员: 8      │ │ 成员: 24     │ │ 成员: 50   ││
│  │              │ │              │ │              │ │            ││
│  │ [进入] [编辑]│ │ [进入] [编辑]│ │ [进入] [编辑]│ │ [进入][编辑]││
│  └──────────────┘ └──────────────┘ └──────────────┘ └────────────┘│
├─────────────────────────────────────────────────────────────────────┤
│  知识库列表 (表格视图)                                               │
│  ┌────────────────────────────────────────────────────────────────┐│
│  │ 名称        │ 描述      │ 文档数 │ 成员数 │ 状态   │ 操作      ││
│  ├────────────────────────────────────────────────────────────────┤│
│  │ 产品文档    │ 产品相关  │ 128   │ 12    │ active │ 进入 编辑 ││
│  │ 技术手册    │ 技术资料  │ 45    │ 8     │ active │ 进入 编辑 ││
│  │ 常见问题    │ FAQ集合   │ 32    │ 24    │ active │ 进入 编辑 ││
│  │ 员工手册    │ HR文档    │ 8     │ 50    │ archived│ 进入 编辑││
│  └────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Specifications

### 1. Header - Search & Actions

```css
.kb-header {
  padding: 24px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.kb-search {
  flex: 1;
  max-width: 400px;
  position: relative;
}

.kb-search input {
  width: 100%;
  padding: 12px 16px 12px 44px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #F8FAFC;
  font-size: 15px;
  transition: all 200ms ease;
}

.kb-search input:focus {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

.kb-search input::placeholder {
  color: #64748B;
}

.kb-search-icon {
  position: absolute;
  left: 14px;
  top: 50%;
  transform: translateY(-50%);
  color: #64748B;
}

/* 视图切换 */
.kb-view-toggle {
  display: flex;
  gap: 4px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  padding: 4px;
}

.kb-view-btn {
  padding: 8px 12px;
  border-radius: 6px;
  color: #64748B;
  cursor: pointer;
  transition: all 150ms ease;
}

.kb-view-btn:hover {
  color: #F8FAFC;
}

.kb-view-btn.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

/* 创建按钮 */
.kb-create-btn {
  padding: 12px 20px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  font-weight: 600;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 200ms ease;
}

.kb-create-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}
```

---

### 2. Knowledge Base Card (Card View)

```css
.kb-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  padding: 24px;
}

.kb-card {
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 200ms ease;
  position: relative;
}

.kb-card:hover {
  border-color: #22C55E;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.kb-card.archived {
  opacity: 0.6;
}

.kb-card.archived:hover {
  opacity: 0.8;
}

/* 图标和颜色标识 */
.kb-card-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  font-size: 24px;
}

/* 知识库信息 */
.kb-card-name {
  font-size: 16px;
  font-weight: 600;
  color: #F8FAFC;
  margin-bottom: 4px;
}

.kb-card-desc {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 16px;
}

/* 统计信息 */
.kb-card-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.kb-stat {
  display: flex;
  align-items: center;
  gap: 6px;
}

.kb-stat-icon {
  color: #64748B;
}

.kb-stat-value {
  font-size: 14px;
  font-weight: 500;
  color: #F8FAFC;
}

.kb-stat-label {
  font-size: 12px;
  color: #64748B;
}

/* 状态标签 */
.kb-card-status {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

.kb-card-status.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.kb-card-status.archived {
  background: rgba(100, 116, 139, 0.2);
  color: #94A3B8;
}

/* 操作按钮 */
.kb-card-actions {
  display: flex;
  gap: 8px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.kb-action-btn {
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 150ms ease;
}

.kb-action-btn.primary {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.kb-action-btn.primary:hover {
  background: rgba(34, 197, 94, 0.25);
}

.kb-action-btn.secondary {
  background: rgba(255, 255, 255, 0.05);
  color: #94A3B8;
}

.kb-action-btn.secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}
```

---

### 3. Knowledge Base Table (Table View)

```css
.kb-table-container {
  padding: 24px;
}

.kb-table {
  width: 100%;
  border-collapse: collapse;
}

.kb-table th {
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.03);
  color: #64748B;
  font-size: 13px;
  font-weight: 500;
  text-align: left;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.kb-table td {
  padding: 16px;
  color: #F8FAFC;
  font-size: 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.kb-table tr:hover td {
  background: rgba(255, 255, 255, 0.03);
}

.kb-table tr.archived td {
  opacity: 0.6;
}

/* 名称列 */
.kb-table-name {
  display: flex;
  align-items: center;
  gap: 12px;
}

.kb-table-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 状态列 */
.kb-table-status {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

/* 操作列 */
.kb-table-actions {
  display: flex;
  gap: 8px;
}
```

---

### 4. Create/Edit Modal

```css
.kb-modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.kb-modal {
  width: 90%;
  max-width: 560px;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  overflow: hidden;
}

.kb-modal-header {
  padding: 20px 24px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.kb-modal-title {
  font-size: 18px;
  font-weight: 600;
  color: #F8FAFC;
}

.kb-modal-close {
  width: 32px;
  height: 32px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748B;
  cursor: pointer;
  transition: all 150ms ease;
}

.kb-modal-close:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.kb-modal-body {
  padding: 24px;
}

.kb-modal-footer {
  padding: 16px 24px;
  background: rgba(255, 255, 255, 0.03);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 表单字段 */
.kb-form-group {
  margin-bottom: 20px;
}

.kb-form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #F8FAFC;
  margin-bottom: 8px;
}

.kb-form-hint {
  font-size: 12px;
  color: #64748B;
  margin-top: 4px;
}

.kb-form-input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
  transition: all 200ms ease;
}

.kb-form-input:focus {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

.kb-form-input::placeholder {
  color: #64748B;
}

/* Embedding 模型选择 (锁定) */
.kb-form-locked {
  background: rgba(100, 116, 139, 0.1);
  color: #94A3B8;
  cursor: not-allowed;
  display: flex;
  align-items: center;
  gap: 8px;
}

.kb-form-locked-icon {
  color: #64748B;
}

/* 参数配置组 */
.kb-config-group {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 16px;
  margin-bottom: 20px;
}

.kb-config-title {
  font-size: 14px;
  font-weight: 500;
  color: #F8FAFC;
  margin-bottom: 12px;
}

.kb-config-row {
  display: flex;
  gap: 16px;
}

.kb-config-field {
  flex: 1;
}

.kb-config-label {
  font-size: 12px;
  color: #64748B;
  margin-bottom: 6px;
}

.kb-config-input {
  width: 100%;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 6px;
  color: #F8FAFC;
  font-size: 14px;
}

.kb-config-input:focus {
  border-color: #22C55E;
}

/* 所属团队选择 */
.kb-team-select {
  position: relative;
}

.kb-team-dropdown {
  width: 100%;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.kb-team-dropdown:hover {
  border-color: #22C55E;
}
```

---

### 5. Member Management Panel

```css
.kb-member-panel {
  padding: 24px;
  background: rgba(255, 255, 255, 0.03);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.kb-member-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.kb-member-title {
  font-size: 16px;
  font-weight: 500;
  color: #F8FAFC;
}

.kb-member-add-btn {
  padding: 8px 16px;
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 150ms ease;
}

.kb-member-add-btn:hover {
  background: rgba(34, 197, 94, 0.25);
}

/* 成员列表 */
.kb-member-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.kb-member-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
  transition: background 150ms ease;
}

.kb-member-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.kb-member-avatar {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: rgba(34, 197, 94, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #22C55E;
  font-weight: 500;
}

.kb-member-name {
  flex: 1;
  font-size: 14px;
  color: #F8FAFC;
}

.kb-member-role {
  padding: 4px 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  font-size: 12px;
  color: #94A3B8;
}

.kb-member-role.admin {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.kb-member-role.editor {
  background: rgba(59, 130, 246, 0.15);
  color: #3B82F6;
}

/* 角色下拉 */
.kb-role-dropdown {
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
  font-size: 12px;
  color: #94A3B8;
  cursor: pointer;
}

.kb-role-dropdown:hover {
  background: rgba(255, 255, 255, 0.1);
}

/* 删除按钮 */
.kb-member-remove {
  width: 28px;
  height: 28px;
  background: transparent;
  color: #64748B;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 150ms ease;
}

.kb-member-remove:hover {
  background: rgba(239, 68, 68, 0.1);
  color: #EF4444;
}
```

---

### 6. Reindex Modal

```css
.reindex-modal {
  max-width: 400px;
}

.reindex-warning {
  padding: 16px;
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 10px;
  margin-bottom: 20px;
  display: flex;
  gap: 12px;
}

.reindex-warning-icon {
  color: #F59E0B;
}

.reindex-warning-text {
  font-size: 14px;
  color: #F8FAFC;
  line-height: 1.5;
}

/* 进度显示 */
.reindex-progress {
  margin-top: 16px;
}

.reindex-progress-bar {
  height: 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  overflow: hidden;
}

.reindex-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #22C55E 0%, #16A34A 100%);
  border-radius: 4px;
  transition: width 300ms ease;
}

.reindex-progress-text {
  margin-top: 8px;
  font-size: 13px;
  color: #94A3B8;
}
```

---

### 7. Delete Confirmation Modal

```css
.delete-modal {
  max-width: 400px;
}

.delete-warning {
  padding: 16px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 10px;
  margin-bottom: 20px;
}

.delete-warning-title {
  font-size: 16px;
  font-weight: 500;
  color: #EF4444;
  margin-bottom: 8px;
}

.delete-warning-text {
  font-size: 14px;
  color: #F8FAFC;
  line-height: 1.5;
}

.delete-modal-actions {
  display: flex;
  gap: 12px;
}

.delete-btn-cancel {
  flex: 1;
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.05);
  color: #F8FAFC;
  border-radius: 8px;
  cursor: pointer;
  transition: all 150ms ease;
}

.delete-btn-cancel:hover {
  background: rgba(255, 255, 255, 0.1);
}

.delete-btn-confirm {
  flex: 1;
  padding: 12px 20px;
  background: #EF4444;
  color: white;
  border-radius: 8px;
  cursor: pointer;
  transition: all 150ms ease;
}

.delete-btn-confirm:hover {
  background: #DC2626;
}
```

---

## Animation Guidelines

### Card Hover

```css
.kb-card {
  transition: all 200ms ease;
}

.kb-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}
```

### Modal Entrance

```css
.kb-modal-overlay {
  animation: fadeIn 0.2s ease;
}

.kb-modal {
  animation: slideUp 0.3s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}
```

---

## Responsive Breakpoints

| 断点 | 宽度 | 卡片网格 | 表格 | 搜索 |
|------|------|----------|------|------|
| Desktop | ≥1280px | 4列 | 完整显示 | 400px |
| Tablet Large | 1024-1279px | 3列 | 完整显示 | 300px |
| Tablet | 768-1023px | 2列 | 部分列隐藏 | 100% |
| Mobile | <768px | 1列 | 卡片替代 | 100% |

### Mobile Card Layout

```css
@media (max-width: 767px) {
  .kb-header {
    flex-direction: column;
    gap: 12px;
  }

  .kb-search {
    max-width: 100%;
  }

  .kb-header-actions {
    width: 100%;
    display: flex;
    justify-content: space-between;
  }

  .kb-grid {
    grid-template-columns: 1fr;
    padding: 16px;
  }

  /* 表格隐藏，仅显示卡片 */
  .kb-table-container {
    display: none;
  }
}
```

---

## Empty State

```css
.kb-empty {
  padding: 64px 24px;
  text-align: center;
}

.kb-empty-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 24px;
  color: #22C55E;
}

.kb-empty-title {
  font-size: 18px;
  font-weight: 500;
  color: #F8FAFC;
  margin-bottom: 8px;
}

.kb-empty-desc {
  font-size: 14px;
  color: #64748B;
  margin-bottom: 24px;
  max-width: 320px;
}

.kb-empty-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  font-weight: 600;
  border-radius: 10px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: all 200ms ease;
}

.kb-empty-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}
```

---

## Accessibility Requirements

1. **表格:** 使用 `<thead>` 和 `<tbody>`，添加 `aria-label="知识库列表"`
2. **操作按钮:** 每个按钮有 `aria-label`，如 "编辑知识库 产品文档"
3. **模态框:** `aria-modal="true"`，`aria-labelledby` 指向标题
4. **状态标签:** 使用语义化颜色 + 文字描述
5. **键盘导航:**
   - Tab 顺序: 搜索 → 视图切换 → 创建按钮 → 卡片/表格行
   - Enter: 打开知识库详情或编辑
   - Escape: 关闭模态框

---

## Pre-Delivery Checklist

- [ ] 卡片 hover 有上浮 + 光晕效果
- [ ] 表格行 hover 有背景变化
- [ ] 视图切换按钮 active 状态明显
- [ ] 创建按钮有渐变背景 + hover 上浮
- [ ] 模态框有 backdrop blur + 进入动画
- [ ] Embedding 模型字段锁定状态明显
- [ ] 成员角色不同颜色区分 (admin/editor/viewer)
- [ ] 删除确认有红色警告样式
- [ ] 空状态有友好提示 + 创建引导
- [ ] 响应式: 移动端隐藏表格，仅显示卡片
- [ ] 键盘导航正常工作
- [ ] cursor-pointer on all clickable elements