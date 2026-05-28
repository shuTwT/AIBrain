# Chat Page Overrides

> **PROJECT:** RAG Knowledge Base
> **Page Type:** AI Chat / Q&A Interface
> **Last Updated:** 2026-05-28

> ⚠️ **IMPORTANT:** Rules in this file **override** the Master file (`design-system/MASTER.md`).
> Only deviations from the Master are documented here. For all other rules, refer to the Master.

---

## Page Purpose

智能问答核心功能页面，用户通过自然语言提问，系统基于 RAG 流水线返回答案，支持 SSE 流式输出、来源引用、追问和对话历史管理。

**核心交互：**
- 选择知识库范围
- 输入问题 → SSE 流式返回答案
- 查看引用来源 → 点击查看原文
- 追问（基于上下文）
- 新对话 / 历史对话续问

---

## Layout Structure

```
┌─────────────────────────────────────────────────────────────────────┐
│  Sidebar (对话历史列表)          │  Main Chat Area                  │
│  ┌─────────────────────┐        │                                  │
│  │ 🔍 搜索对话          │        │  ┌────────────────────────────┐ │
│  │ ───────────────────│        │  │  知识库选择下拉              │ │
│  │ 📝 新对话           │        │  └────────────────────────────┘ │
│  │                     │        │                                  │
│  │ 对话列表:           │        │  ┌────────────────────────────┐ │
│  │ • 今天              │        │  │                            │ │
│  │   - 对话标题 1      │        │  │  消息区域                   │ │
│  │   - 对话标题 2      │        │  │  (user + assistant bubbles) │ │
│  │ • 昨天              │        │  │                            │ │
│  │   - 对话标题 3      │        │  │  ┌──────────────────────┐  │ │
│  │ • 更早              │        │  │  │ 🤖 AI 回答 (流式)     │  │ │
│  │   ...               │        │  │  │                      │  │ │
│  │                     │        │  │  │ ┌─ 来源引用卡片 ────┐│  │ │
│  └─────────────────────┘        │  │  │ │ 📄 文档名         ││  │ │
│                                 │  │  │ │ 引用片段预览...   ││  │ │
│                                 │  │  │ │ [查看原文]        ││  │ │
│                                 │  │  │ └──────────────────┘│  │ │
│                                 │  │  └──────────────────────┘  │ │
│                                 │  └────────────────────────────┘ │
│                                 │                                  │
│                                 │  ┌────────────────────────────┐ │
│                                 │  │  输入区                     │ │
│                                 │  │  [─────────────────────]   │ │
│                                 │  │  Shift+Enter 换行          │ │
│                                 │  │                    [发送] │ │
│                                 │  └────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Specifications

### 1. Sidebar - Conversation List

**宽度:** 280px (可折叠至 60px 图标模式)

```css
.chat-sidebar {
  width: 280px;
  background: #0F172A;
  border-right: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-direction: column;
  transition: width 300ms ease;
}

.chat-sidebar.collapsed {
  width: 60px;
}

/* 搜索框 */
.sidebar-search input {
  width: 100%;
  padding: 10px 12px 10px 36px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  font-size: 14px;
  transition: all 200ms ease;
}

.sidebar-search input:focus {
  border-color: #22C55E;
  background: rgba(34, 197, 94, 0.05);
}

/* 新对话按钮 */
.new-chat-btn {
  margin: 8px 16px;
  padding: 12px 16px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  font-weight: 600;
  border-radius: 8px;
  cursor: pointer;
  transition: all 200ms ease;
}

.new-chat-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

/* 对话列表 */
.conversation-item {
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 200ms ease;
}

.conversation-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.conversation-item.active {
  background: rgba(34, 197, 94, 0.1);
  border-left: 2px solid #22C55E;
}

/* 删除按钮 (hover 显示) */
.conversation-delete {
  opacity: 0;
  color: #EF4444;
  transition: opacity 200ms ease;
}

.conversation-item:hover .conversation-delete {
  opacity: 1;
}
```

---

### 2. Knowledge Base Selector

**位置:** 主聊天区顶部
**样式:** 下拉选择器，支持多选

```css
.kb-selector {
  padding: 16px 24px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.kb-selector-btn {
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #F8FAFC;
  cursor: pointer;
  min-width: 200px;
  transition: all 200ms ease;
}

.kb-selector-btn:hover,
.kb-selector-btn.open {
  border-color: #22C55E;
}

/* 已选标签 */
.kb-tag {
  padding: 4px 12px;
  background: rgba(34, 197, 94, 0.15);
  color: #22C55E;
  font-size: 12px;
  border-radius: 16px;
}
```

---

### 3. Message Area

**布局:** 垂直滚动，消息气泡堆叠

```css
.message-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 用户消息 */
.message-user-content {
  max-width: 70%;
  padding: 16px 20px;
  background: linear-gradient(135deg, #22C55E 0%, #16A34A 100%);
  color: #0F172A;
  border-radius: 16px 16px 4px 16px;
  font-size: 15px;
  line-height: 1.6;
}

/* AI 消息 */
.message-assistant-content {
  max-width: 80%;
  padding: 16px 20px;
  background: #1E293B;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px 16px 16px 4px;
  font-size: 15px;
  line-height: 1.7;
  color: #F8FAFC;
}

/* 流式输出光标 */
.streaming-cursor {
  display: inline-block;
  width: 8px;
  height: 18px;
  background: #22C55E;
  margin-left: 2px;
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

/* 代码块 */
.message-code-block {
  margin: 12px 0;
  background: #0F172A;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.message-code-content {
  padding: 12px 16px;
  font-family: 'Fira Code', monospace;
  font-size: 13px;
  color: #E2E8F0;
  overflow-x: auto;
}
```

---

### 4. Source Reference Cards

**位置:** AI 回答下方
**样式:** 可折叠的引用卡片

```css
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
}

.sources-count {
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 11px;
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

.source-preview {
  font-size: 13px;
  color: #94A3B8;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
```

---

### 5. Input Area

**位置:** 底部固定
**功能:** 多行输入 + 发送按钮

```css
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
  padding: 14px 16px;
  padding-right: 60px;
  background: transparent;
  border: none;
  color: #F8FAFC;
  font-size: 15px;
  resize: none;
  outline: none;
}

.input-send-btn {
  position: absolute;
  right: 12px;
  bottom: 12px;
  width: 40px;
  height: 40px;
  background: #22C55E;
  border-radius: 10px;
  color: #0F172A;
  cursor: pointer;
  transition: all 200ms ease;
}

.input-send-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.input-send-btn:disabled {
  background: #64748B;
  cursor: not-allowed;
}

/* 输入提示 */
.input-hint {
  font-size: 12px;
  color: #64748B;
  padding: 8px 16px 0;
}

.input-hint-key kbd {
  padding: 2px 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}
```

---

### 6. Loading & Error States

**AI 思考中:**

```css
.ai-thinking {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px 20px;
  background: #1E293B;
  border-radius: 16px;
  color: #64748B;
}

.ai-thinking-dot {
  width: 6px;
  height: 6px;
  background: #22C55E;
  border-radius: 50%;
  animation: thinking 1.4s ease-in-out infinite;
}

.ai-thinking-dot:nth-child(1) { animation-delay: 0ms; }
.ai-thinking-dot:nth-child(2) { animation-delay: 200ms; }
.ai-thinking-dot:nth-child(3) { animation-delay: 400ms; }

@keyframes thinking {
  0%, 80%, 100% { opacity: 0.3; transform: scale(0.8); }
  40% { opacity: 1; transform: scale(1); }
}
```

**错误状态:**

```css
.message-error {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 16px;
  padding: 16px 20px;
}

.message-error-retry {
  margin-top: 12px;
  padding: 8px 16px;
  background: rgba(239, 68, 68, 0.2);
  color: #EF4444;
  border-radius: 6px;
  cursor: pointer;
}
```

---

## Animation Guidelines

### SSE Streaming

```css
/* Token 逐字出现 */
.message-token {
  animation: fadeIn 0.1s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* 消息气泡进入 */
.message-enter {
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
```

---

## Responsive Breakpoints

| 断点 | 宽度 | Sidebar | Message Width |
|------|------|---------|---------------|
| Desktop | ≥1280px | 280px 固定 | User 70%, AI 80% |
| Tablet | 768-1279px | 可折叠 | User 80%, AI 90% |
| Mobile | <768px | 隐藏/抽屉 | User 90%, AI 95% |

---

## Keyboard Shortcuts

| 快捷键 | 功能 |
|--------|------|
| `Ctrl/Cmd + N` | 新对话 |
| `Enter` | 发送消息 |
| `Shift + Enter` | 换行 |
| `Escape` | 关闭下拉/取消 |

---

## Pre-Delivery Checklist

- [ ] SSE 流式输出有打字机效果 + 光标闪烁
- [ ] 输入框 focus 时边框变绿
- [ ] 发送按钮禁用状态明显区分
- [ ] 来源引用可展开/折叠
- [ ] 对话列表 hover 有反馈 + active 状态明显
- [ ] 空状态有友好提示
- [ ] 错误状态有重试按钮
- [ ] 响应式: Sidebar 在移动端可隐藏
- [ ] 键盘快捷键正常工作
- [ ] prefers-reduced-motion 时禁用动画
- [ ] 代码块有复制功能
