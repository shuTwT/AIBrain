# Documents Page Overrides

> **PROJECT:** RAG Knowledge Base
> **Page Type:** Document Management (Upload + List + Status)
> **Last Updated:** 2026-05-28

> ⚠️ **IMPORTANT:** Rules in this file **override** the Master file (`design-system/MASTER.md`).
> Only deviations from the Master are documented here. For all other rules, refer to the Master.

---

## Page Purpose

文档管理页面，用于上传、管理、预览知识库中的文档，展示文档处理状态（pending/indexing/indexed/failed），支持重新索引、删除、下载和分块预览。

**核心功能：**
- 文档上传（单文件/批量、拖拽上传）
- 文档列表（状态、分块数、上传时间）
- 文档状态实时更新（pending → indexing → indexed/failed）
- 重新索引、删除、下载原始文件
- 分块预览（查看解析后的 chunk）

**文档状态：**
- `pending`: 等待处理
- `indexing`: 正在解析/向量化
- `indexed`: 索引完成
- `failed`: 处理失败

---

## Layout Structure

```
┌─────────────────────────────────────────────────────────────────────┐
│  Header: 文档管理 + 所属知识库信息                                    │
│  ┌────────────────────────────────────────────────────────────────┐│
│  │ 📚 知识库: 产品文档                            [返回知识库列表] ││
│  └────────────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────────────┤
│  Upload Area                                                        │
│  ┌────────────────────────────────────────────────────────────────┐│
│  │            📁 拖拽文件到此处上传                                 ││
│  │            支持 PDF/Word/Excel/PPT/MD/TXT/HTML                 ││
│  │            单文件 ≤ 100MB，批量 ≤ 20个                          ││
│  └────────────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────────────┤
│  Document List                                                      │
│  ┌────────────────────────────────────────────────────────────────┐│
│  │ 🔍 搜索...        状态: [全部][索引中][已完成][失败]            ││
│  ├────────────────────────────────────────────────────────────────┤│
│  │ 文档名        │ 类型  │ 大小    │ 分块数 │ 状态   │ 操作      ││
│  │ 产品手册.pdf  │ PDF   │ 2.4MB   │ 128    │ ✓ 已完成│ 下载 删除 ││
│  │ 技术文档.docx │ Word  │ 1.2MB   │ 45     │ ⟳ 索引中│ -         ││
│  │ FAQ.md       │ MD    │ 32KB    │ 8      │ ✗ 失败 │ 重试 删除 ││
│  └────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Specifications

### 1. Header - Knowledge Base Info

```css
.doc-header {
  padding: 20px 24px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.doc-header-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
}

.doc-back-btn {
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #94A3B8;
  border-radius: 8px;
  cursor: pointer;
}

.doc-back-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}
```

---

### 2. Upload Area - Drag & Drop

```css
.upload-dropzone {
  border: 2px dashed rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 200ms ease;
  background: rgba(255, 255, 255, 0.03);
}

.upload-dropzone:hover {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

.upload-dropzone.dragging {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.1);
  transform: scale(1.02);
}

.upload-dropzone-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto 16px;
  color: #64748B;
}

.upload-dropzone:hover .upload-dropzone-icon {
  color: #22C55E;
}

/* 上传队列 */
.upload-queue {
  margin-top: 16px;
  display: flex;
  gap: 12px;
}

.upload-queue-item {
  width: 160px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}

.upload-queue-bar {
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.upload-queue-progress {
  height: 100%;
  background: linear-gradient(90deg, #22C55E 0%, #16A34A 100%);
  transition: width 200ms ease;
}
```

---

### 3. Document Table

```css
.doc-table th {
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.03);
  color: #64748B;
  font-size: 13px;
  font-weight: 500;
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

/* 文件类型图标颜色 */
.doc-file-icon.pdf { background: rgba(239, 68, 68, 0.15); color: #EF4444; }
.doc-file-icon.word { background: rgba(59, 130, 246, 0.15); color: #3B82F6; }
.doc-file-icon.excel { background: rgba(34, 197, 94, 0.15); color: #22C55E; }
.doc-file-icon.ppt { background: rgba(249, 115, 22, 0.15); color: #F97316; }
.doc-file-icon.md { background: rgba(100, 116, 139, 0.15); color: #64748B; }
.doc-file-icon.txt { background: rgba(100, 116, 139, 0.1); color: #94A3B8; }
.doc-file-icon.html { background: rgba(168, 85, 247, 0.15); color: #A855F7; }
```

---

### 4. Status Badges

```css
.doc-status-badge {
  padding: 6px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 6px;
}

.doc-status-badge.indexed {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}

.doc-status-badge.indexing {
  background: rgba(59, 130, 246, 0.15);
  color: #3B82F6;
}

.doc-status-badge.pending {
  background: rgba(100, 116, 139, 0.15);
  color: #94A3B8;
}

.doc-status-badge.failed {
  background: rgba(239, 68, 68, 0.15);
  color: #EF4444;
}

/* 索引中 spinner */
.doc-status-spinner {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(59, 130, 246, 0.3);
  border-top-color: #3B82F6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
```

---

### 5. Action Buttons

```css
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
  transition: all 150ms ease;
}

.doc-action-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.doc-action-btn.download:hover {
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
}

.doc-action-btn.delete:hover {
  background: rgba(239, 68, 68, 0.1);
  color: #EF4444;
}

.doc-action-btn.retry:hover {
  background: rgba(59, 130, 246, 0.1);
  color: #3B82F6;
}
```

---

### 6. Chunk Preview Modal

```css
.chunk-modal {
  width: 90%;
  max-width: 720px;
  background: #1E293B;
  border-radius: 16px;
}

.chunk-item {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 16px;
}

.chunk-item:hover {
  border-color: #22C55E;
}

.chunk-item-number {
  padding: 4px 10px;
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
  border-radius: 6px;
  font-size: 12px;
}

.chunk-item-content {
  font-size: 14px;
  color: #E2E8F0;
  line-height: 1.6;
  white-space: pre-wrap;
}
```

---

### 7. Filters & Search

```css
.doc-filter-btn {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  color: #64748B;
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
}

.doc-filter-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

.doc-filter-btn.active {
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
}
```

---

## Animation Guidelines

### Upload Progress

```css
.upload-queue-progress {
  animation: progressPulse 1.5s ease infinite;
}

@keyframes progressPulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.8; }
}
```

### Status Transition

```css
.doc-status-badge {
  transition: all 300ms ease;
}
```

### Row Delete

```css
.doc-table tr.deleting {
  animation: fadeOut 0.3s ease forwards;
}

@keyframes fadeOut {
  to {
    opacity: 0;
    transform: translateX(-20px);
  }
}
```

---

## Responsive Breakpoints

| 断点 | 宽度 | 搜索 | 筛选 | 表格 |
|------|------|------|------|------|
| Desktop | ≥1024px | 300px | 完整 | 全部列 |
| Tablet | 768-1023px | 200px | 紧凑 | 部分隐藏 |
| Mobile | <768px | 100% | 下拉 | 卡片替代 |

### Mobile Card Layout

```css
@media (max-width: 767px) {
  .doc-table-container {
    display: none;
  }

  .doc-card-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 16px;
  }

  .doc-card {
    background: #1E293B;
    border-radius: 12px;
    padding: 16px;
  }
}
```

---

## Empty State

```css
.doc-empty {
  padding: 64px 24px;
  text-align: center;
}

.doc-empty-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 24px;
  color: #64748B;
}

.doc-empty-upload-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  border-radius: 10px;
  cursor: pointer;
}

.doc-empty-upload-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}
```

---

## Keyboard Shortcuts

| 快捷键 | 功能 |
|--------|------|
| `Ctrl/Cmd + U` | 打开上传 |
| `Ctrl/Cmd + F` | 聚焦搜索 |
| `Enter` | 打开分块预览 |
| `Escape` | 关闭模态框 |

---

## Pre-Delivery Checklist

- [ ] 上传区域拖拽有视觉反馈（边框变绿 + scale）
- [ ] 上传进度条实时更新
- [ ] 文档状态实时更新（pending → indexing → indexed/failed）
- [ ] indexing 状态有 spinner 动画
- [ ] 状态筛选按钮 active 状态明显
- [ ] 文件类型图标颜色区分（PDF 红、Word 蓝、Excel 绿）
- [ ] 操作按钮 hover 有颜色变化
- [ ] 分块预览模态框可滚动 + 分页
- [ ] 删除有淡出动画
- [ ] 空状态有上传引导
- [ ] 响应式: 移动端使用卡片替代表格
- [ ] aria-live 用于状态更新通知