# Dashboard Page Overrides

> **PROJECT:** RAG Knowledge Base
> **Page Type:** Data Overview Dashboard
> **Last Updated:** 2026-05-28

> ⚠️ **IMPORTANT:** Rules in this file **override** the Master file (`design-system/MASTER.md`).
> Only deviations from the Master are documented here. For all other rules, refer to the Master.

---

## Page Purpose

企业内部知识库系统的首页仪表盘，展示关键运营指标和近期活动，帮助用户快速了解系统使用情况。

**目标用户：**
- 普通用户：查看自己有权限的知识库数据
- 管理员：查看全局运营数据

---

## Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│  Header: 欢迎语 + 快捷操作                                    │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐           │
│  │ 知识库   │ │ 文档总数 │ │ 对话总数 │ │ 本周新增 │ ← KPI Cards│
│  │   总数   │ │         │ │         │ │  对话   │           │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘           │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────┐ ┌───────────────────────────┐ │
│  │                         │ │                           │ │
│  │  近30天问答趋势          │ │  知识库文档分布 Top 10    │ │
│  │  (折线图)               │ │  (柱状图)                 │ │
│  │                         │ │                           │ │
│  └─────────────────────────┘ └───────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────┐   │
│  │  近期热门问题 Top 10                                  │   │
│  │  (列表 + 点击跳转对话)                                │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Specifications

### 1. KPI Cards (统计卡片)

**布局:** 4列网格，响应式收缩

```css
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

@media (max-width: 1024px) {
  .kpi-grid { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 640px) {
  .kpi-grid { grid-template-columns: 1fr; }
}
```

**卡片样式:**

```css
.kpi-card {
  background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
  border: 1px solid rgba(34, 197, 94, 0.2);
  border-radius: 12px;
  padding: 20px 24px;
  transition: all 200ms ease;
  cursor: default;
}

.kpi-card:hover {
  border-color: rgba(34, 197, 94, 0.4);
  transform: translateY(-2px);
}

.kpi-value {
  font-size: 32px;
  font-weight: 700;
  color: #22C55E; /* Accent green */
  line-height: 1;
}

.kpi-label {
  font-size: 14px;
  color: #94A3B8;
  margin-top: 8px;
}

.kpi-change {
  font-size: 12px;
  color: #22C55E;
  margin-top: 4px;
}

.kpi-change.negative {
  color: #EF4444;
}
```

**数据字段:**

| 卡片 | 数值来源 | 增长计算 |
|------|----------|----------|
| 知识库总数 | 用户可见知识库 count | vs 上周 |
| 文档总数 | 用户可见文档 count | vs 上周 |
| 对话总数 | 用户/全局对话 count | vs 上周 |
| 本周新增对话 | 近7天对话 count | vs 上周同期 |

---

### 2. Trend Chart (问答趋势图)

**图表类型:** 折线图 (Line Chart)
**数据:** 近30天每日对话数量
**库推荐:** Chart.js / Recharts / ECharts

```css
.chart-container {
  background: #0F172A;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 24px;
  height: 320px;
}
```

**图表配色:**

| 元素 | 颜色 |
|------|------|
| 折线 | `#22C55E` (accent) |
| 填充渐变 | `rgba(34, 197, 94, 0.1)` |
| 网格线 | `rgba(255, 255, 255, 0.05)` |
| 坐标轴文字 | `#94A3B8` |
| 悬停点 | `#22C55E` + 光晕 |

**交互:**
- Hover 显示具体数值 tooltip
- 点击某天可跳转到该天对话列表

---

### 3. Distribution Chart (文档分布图)

**图表类型:** 横向柱状图 (Horizontal Bar Chart)
**数据:** 各知识库文档数量 Top 10
**排序:** 按文档数降序

```css
.bar-chart {
  --bar-height: 32px;
  --bar-gap: 8px;
}

.bar-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: var(--bar-gap);
}

.bar-label {
  width: 120px;
  font-size: 13px;
  color: #F8FAFC;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.bar-track {
  flex: 1;
  height: 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #22C55E 0%, #16A34A 100%);
  border-radius: 4px;
  transition: width 500ms ease-out;
}

.bar-value {
  width: 60px;
  font-size: 13px;
  color: #94A3B8;
  text-align: right;
}
```

**交互:**
- Hover 高亮当前柱
- 点击跳转到对应知识库详情

---

### 4. Hot Questions List (热门问题)

**布局:** 列表形式，带排名序号

```css
.hot-questions {
  background: #0F172A;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  overflow: hidden;
}

.question-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  transition: background 200ms ease;
  cursor: pointer;
}

.question-item:hover {
  background: rgba(34, 197, 94, 0.05);
}

.question-item:last-child {
  border-bottom: none;
}

.question-rank {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(34, 197, 94, 0.1);
  color: #22C55E;
  font-size: 12px;
  font-weight: 600;
  border-radius: 6px;
}

.question-rank.top-3 {
  background: #22C55E;
  color: #0F172A;
}

.question-text {
  flex: 1;
  font-size: 14px;
  color: #F8FAFC;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.question-count {
  font-size: 12px;
  color: #94A3B8;
}
```

**交互:**
- 点击跳转到对话详情
- Hover 显示完整问题 tooltip

---

## Animation Guidelines

### Loading States

```css
/* KPI Card Skeleton */
.kpi-skeleton {
  background: linear-gradient(90deg, #1E293B 25%, #334155 50%, #1E293B 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 12px;
  height: 100px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Chart Loading */
.chart-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 320px;
  color: #94A3B8;
}

.chart-loading::after {
  content: '';
  width: 32px;
  height: 32px;
  border: 3px solid rgba(34, 197, 94, 0.2);
  border-top-color: #22C55E;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
```

### Data Entrance Animations

```css
/* KPI Value Count-up */
.kpi-value {
  animation: countUp 0.8s ease-out forwards;
}

/* Chart Bars Stagger */
.bar-fill {
  animation: barGrow 0.6s ease-out forwards;
}

.bar-item:nth-child(1) .bar-fill { animation-delay: 0ms; }
.bar-item:nth-child(2) .bar-fill { animation-delay: 50ms; }
.bar-item:nth-child(3) .bar-fill { animation-delay: 100ms; }
/* ... continue pattern */

@keyframes barGrow {
  from { width: 0; }
  to { width: var(--target-width); }
}
```

---

## Responsive Breakpoints

| 断点 | 宽度 | KPI Cards | Charts | Hot Questions |
|------|------|-----------|--------|---------------|
| Desktop | ≥1024px | 4列 | 2列并排 | 完整列表 |
| Tablet | 768-1023px | 2列 | 2列并排 | 完整列表 |
| Mobile | <768px | 1列 | 单列堆叠 | 紧凑列表 |

---

## Accessibility Requirements

1. **图表替代文本:** 所有图表提供 `<caption>` 或 `aria-label`
2. **数据表格:** 图表旁边提供数据表格下载/展开选项
3. **键盘导航:** 列表项可通过 Tab 聚焦，Enter 激活
4. **Focus States:** 所有可点击元素有明显的 focus ring

---

## State Variations

### Empty State

```html
<div class="empty-state">
  <svg class="empty-icon">...</svg>
  <p class="empty-title">暂无数据</p>
  <p class="empty-desc">开始使用知识库后，这里将展示统计数据</p>
  <button class="btn-primary">创建知识库</button>
</div>
```

### Error State

```html
<div class="error-state">
  <svg class="error-icon">...</svg>
  <p class="error-title">加载失败</p>
  <p class="error-desc">无法获取统计数据，请稍后重试</p>
  <button class="btn-secondary">重新加载</button>
</div>
```

---

## Pre-Delivery Checklist

- [ ] KPI 卡片数值动态更新（count-up 动画）
- [ ] 图表响应式适配
- [ ] 列表项 hover 有视觉反馈 + cursor-pointer
- [ ] Loading skeleton 显示流畅
- [ ] Empty state 友好提示
- [ ] 图表有 aria-label 或 caption
- [ ] 数据刷新时有加载指示
