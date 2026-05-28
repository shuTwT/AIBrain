# RAG 企业内部知识库问答系统 — 需求规格说明书

> 版本：v1.0 | 日期：2026-05-28

---

## 1. 项目概述

### 1.1 项目背景

企业内部存在大量分散在不同系统、文档和知识载体中的信息，员工检索效率低、跨部门知识复用困难。本系统旨在构建一套基于 RAG（Retrieval-Augmented Generation）架构的智能问答平台，将企业内部知识结构化入库，通过自然语言交互实现精准、可溯源的知识检索与问答。

### 1.2 系统目标

| 目标 | 说明 |
|------|------|
| 知识沉淀 | 支持多格式文档上传、自动解析分块、向量化入库 |
| 精准问答 | 基于 RAG 流水线，回答有据可查、来源可追溯 |
| 权限隔离 | 知识库绑定组织/角色，不同团队数据物理隔离 |
| 易于集成 | LLM 通过 OpenAI 兼容 API 接入，模型与系统解耦 |
| 流式体验 | SSE 流式输出，问答响应实时可见 |

### 1.3 目标用户

- **普通用户**：通过问答界面检索知识库
- **知识管理员**：维护知识库、上传/管理文档
- **系统管理员**：管理用户、角色、系统配置

---

## 2. 技术架构

### 2.1 技术栈

| 层次 | 技术选型 | 说明 |
|------|----------|------|
| 前端 | Vue 3 + shadcn-vue | 组合式 API，TypeScript |
| 后端 | Python 3.11+ / FastAPI | 异步框架，自动 OpenAPI 文档 |
| ORM | SQLAlchemy 2.0 + Alembic | 异步模式，Alembic 管理迁移 |
| 关系数据库 | PostgreSQL | 用户、知识库元数据、对话记录 |
| 向量数据库 | Chroma | 嵌入式向量存储，轻量部署 |
| LLM 接入 | OpenAI 兼容 API | 统一接口，支持任意兼容服务 |
| Embedding | Qwen/Qwen3-Embedding-8B | 通过 OpenAI 兼容 API 调用，默认模型 |
| RAG 框架 | LangChain | 文档加载、分块、检索、生成链 |
| 任务队列 | Celery + Redis | 文档解析等异步任务 |
| 对象存储 | MinIO / 本地文件系统 | 文档原始文件存储 |
| 认证 | OIDC | 企业 SSO 集成 |

### 2.2 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                      前端 (Vue3)                         │
│  ┌────────┬──────────┬──────────┬────────┬─────────────┐│
│  │数据概览│知识库管理│文档管理  │智能问答│对话历史      ││
│  └───┬────┴────┬─────┴────┬─────┴───┬────┴───────┬─────┘│
└──────┼─────────┼──────────┼─────────┼────────────┼──────┘
       │         │          │         │SSE         │
───────┼─────────┼──────────┼─────────┼────────────┼───────
       ▼         ▼          ▼         ▼            ▼
┌─────────────────────────────────────────────────────────┐
│                  后端 API (FastAPI)                       │
│  ┌──────────┐ ┌──────────┐ ┌───────────┐ ┌───────────┐ │
│  │认证/权限  │ │知识库服务│ │文档处理   │ │问答服务   │ │
│  │(OIDC+RBAC)│ │          │ │(解析/分块)│ │(RAG Chain)│ │
│  └─────┬────┘ └─────┬────┘ └─────┬─────┘ └─────┬─────┘ │
│        │            │            │              │        │
│  ┌─────┴────────────┴────────────┴──────────────┴─────┐ │
│  │              数据访问层 (Repository)                 │ │
│  └──┬─────────────┬──────────────────┬─────────────────┘ │
└─────┼─────────────┼──────────────────┼───────────────────┘
      ▼             ▼                  ▼
┌───────────┐ ┌───────────┐  ┌──────────────────┐
│ PostgreSQL │ │  Chroma   │  │ OpenAI 兼容 API  │
│ (关系数据) │ │ (向量存储)│  │ (LLM/Embedding) │
└───────────┘ └───────────┘  └──────────────────┘
                                     │
                              ┌──────┴──────┐
                              │ Celery+Redis │
                              │ (异步任务)   │
                              └─────────────┘
```

### 2.3 RAG 核心流水线

```
用户提问 → Query Embedding → Chroma 相似检索 → 上下文构建
    → Prompt 组装 → LLM 生成 (SSE 流式) → 返回回答 + 来源引用
```

**关键参数可配置：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| chunk_size | 文档分块大小（字符数） | 512 |
| chunk_overlap | 分块重叠字符数 | 64 |
| top_k | 检索返回文档片段数 | 5 |
| score_threshold | 相似度阈值 | 0.7 |
| temperature | 生成温度 | 0.1 |

---

## 3. 功能需求

### 3.1 数据概览

系统首页，展示关键运营指标和近期活动。

**数据卡片：**

| 指标 | 说明 |
|------|------|
| 知识库总数 | 当前用户可见的知识库数量 |
| 文档总数 | 当前用户可见的文档总量 |
| 对话总数 | 全平台问答对话数（管理员看全局，普通用户看自己） |
| 本周新增对话 | 近 7 天问答次数 |

**图表：**

| 图表 | 说明 |
|------|------|
| 近 30 天问答趋势 | 折线图，按天统计对话数 |
| 知识库文档分布 | 柱状图，各知识库文档数量 Top 10 |
| 近期热门问题 | 列表，最近 7 天高频问答 Top 10 |

**权限：** 普通用户仅看自己有权限的知识库相关数据，管理员看全局。

---

### 3.2 知识库管理

知识库是文档和向量的顶层组织单元，绑定权限控制访问范围。

#### 3.2.1 知识库属性

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| 名称 | string | 是 | 知识库名称，同一租户内唯一 |
| 描述 | string | 否 | 知识库用途说明 |
| 图标/颜色 | string | 否 | 前端展示标识 |
| Embedding 模型 | string | 是 | 创建时选定，默认 Qwen/Qwen3-Embedding-8B，不可更改（影响向量维度一致性） |
| 分块策略 | json | 是 | chunk_size、chunk_overlap 等参数 |
| 检索策略 | json | 是 | top_k、score_threshold 等参数 |
| 所属团队 | relation | 是 | 绑定组织/团队，控制可见范围 |
| 状态 | enum | 是 | active / archived |

#### 3.2.2 功能列表

| 功能 | 说明 |
|------|------|
| 创建知识库 | 设定名称、描述、Embedding 模型、分块/检索参数、所属团队 |
| 编辑知识库 | 修改描述、分块/检索参数（修改检索参数立即生效，分块参数需重新索引） |
| 归档/删除 | 归档后知识库只读，删除需二次确认并连同向量数据清除 |
| 成员管理 | 为知识库添加/移除成员，设定角色（管理员/编辑者/查看者） |
| 重新索引 | 按当前分块参数重新处理全部文档，重建向量 |

#### 3.2.3 知识库权限模型

```
知识库权限层级：
├── 管理员 (admin)    → 全部操作，包括成员管理、删除
├── 编辑者 (editor)   → 上传/删除文档、编辑知识库信息
└── 查看者 (viewer)   → 仅可基于该知识库问答
```

**权限继承：** 用户通过"团队成员"或"知识库成员"两种途径获得权限，取并集。

---

### 3.3 文档管理

#### 3.3.1 支持的文档格式

| 格式 | 扩展名 | 解析方式 |
|------|--------|----------|
| PDF | .pdf | PyMuPDF 提取文本 + 表格 |
| Word | .docx | python-docx |
| Excel | .xlsx / .csv | 按行/Sheet 分块 |
| PowerPoint | .pptx | python-pptx 提取文本 |
| Markdown | .md | 直接分块，保留标题层级 |
| 纯文本 | .txt | 直接分块 |
| HTML | .html / .htm | BeautifulSoup 提取正文 |

> **首版即全部支持上述 7 种格式。** 预留扩展点：后续可接入 OCR（图片 PDF）、音频转写等。

#### 3.3.2 文档处理流水线

```
上传文件 → 存储原始文件 → 创建文档记录(status: pending)
    → Celery 异步任务：
        → 文档解析（按格式选择 Parser）
        → 文本分块（按知识库 chunk 参数）
        → Embedding 向量化
        → 写入 Chroma
        → 更新文档记录(status: indexed / failed)
```

#### 3.3.3 文档属性

| 字段 | 类型 | 说明 |
|------|------|------|
| 文件名 | string | 原始文件名 |
| 文件大小 | integer | 字节数 |
| 文件类型 | string | MIME type |
| 所属知识库 | relation | FK → knowledge_base |
| 分块数 | integer | 解析后产生的 chunk 数量 |
| 状态 | enum | pending / indexing / indexed / failed |
| 错误信息 | string | 失败时的错误详情 |
| 上传者 | relation | FK → user |
| 创建/更新时间 | datetime | 自动维护 |

#### 3.3.4 功能列表

| 功能 | 说明 |
|------|------|
| 上传文档 | 支持单文件/批量上传，拖拽上传，单个文件上限 100MB |
| 重新索引 | 对单个文档重新执行解析→分块→向量化流程 |
| 删除文档 | 删除文档记录 + 原始文件 + Chroma 中对应向量 |
| 下载原始文件 | 保留原始文件供下载 |
| 查看分块预览 | 展示文档解析后的 chunk 列表及内容，便于调试分块效果 |

---

### 3.4 用户管理

#### 3.4.1 认证方式

| 方式 | 说明 |
|------|------|
| OIDC 登录 | **主要方式**，对接企业 SSO（如 Keycloak、Okta、Azure AD 等） |
| 本地账号 | **仅限初始管理员**，用于系统初始化配置 OIDC 前，可在后台关闭 |

#### 3.4.2 OIDC 集成要求

| 项目 | 说明 |
|------|------|
| 协议 | OpenID Connect (OAuth 2.0 授权码流程) |
| 配置项 | issuer、client_id、client_secret、scope（openid profile email） |
| 自动注册 | 首次 OIDC 登录自动创建本地用户记录，从 ID Token 提取 name/email |
| 组织映射 | 可选：根据 OIDC group/role claim 映射到系统内角色 |
| 登出 | 支持 RP-Initiated Logout |

#### 3.4.3 用户属性

| 字段 | 类型 | 说明 |
|------|------|------|
| 用户名 | string | 唯一，OIDC 登录时从 token 提取或自动生成 |
| 邮箱 | string | OIDC 提供，唯一 |
| 显示名称 | string | 前端展示用 |
| 头像 | string | OIDC 提供 / 默认 |
| 认证来源 | enum | oidc / local |
| 状态 | enum | active / disabled |
| 系统角色 | enum | admin / member |
| 最后登录 | datetime | |

#### 3.4.4 角色与权限

**系统级角色：**

| 角色 | 权限 |
|------|------|
| admin | 全部功能，包括用户管理、系统配置、查看全局数据 |
| member | 使用问答功能、管理自己创建的知识库和文档 |

**知识库级角色：** 见 3.2.3。

**团队：**

| 字段 | 类型 | 说明 |
|------|------|------|
| 团队名称 | string | 如"产品部"、"研发一组" |
| 团队成员 | relation | 关联用户 + 团队角色(admin/member) |
| 关联知识库 | relation | 团队创建的知识库，成员自动获得对应权限 |

#### 3.4.5 功能列表

| 功能 | 说明 |
|------|------|
| 用户列表 | 管理员可查看、搜索、筛选用户 |
| 启用/禁用用户 | 禁用后无法登录，已有对话保留 |
| 团队管理 | 创建/编辑/删除团队，管理团队成员 |
| 系统配置 | OIDC 参数、LLM API 地址/密钥、全局默认参数 |

---

### 3.5 智能问答

核心功能，用户通过自然语言提问，系统基于 RAG 流水线返回答案。

#### 3.5.1 问答界面

| 元素 | 说明 |
|------|------|
| 知识库选择 | 下拉选择或全选，限定检索范围 |
| 输入框 | 支持多行输入，Enter 发送，Shift+Enter 换行 |
| 流式输出 | SSE 推送，逐字/逐句显示（打字机效果） |
| 来源引用 | 回答末尾展示引用的文档片段，点击可查看原文 |
| 追问 | 基于当前对话上下文连续追问 |
| 新对话 | 清空上下文，开始新对话 |

#### 3.5.2 问答流程

```
1. 用户选择知识库 + 输入问题
2. 前端 POST /api/chat/sessions/{session_id}/messages
3. 后端执行 RAG Chain：
   a. 问题 Embedding
   b. Chroma 相似检索（限定知识库 scope + 用户权限）
   c. 检索结果去重 + 相似度过滤
   d. Prompt 组装（系统指令 + 检索上下文 + 对话历史 + 用户问题）
   e. LLM 生成（SSE 流式返回）
4. 前端渲染：
   a. 逐 token 渲染回答
   b. 回答完成后渲染来源引用卡片
5. 后端异步保存完整对话记录
```

#### 3.5.3 Prompt 模板

系统内置默认 Prompt 模板，同时支持知识库级别自定义。

```
你是一个企业内部知识库助手。请基于以下检索到的上下文回答用户问题。
如果上下文中没有相关信息，请明确说明，不要编造答案。
回答时请标注引用来源。

---上下文---
{context}

---对话历史---
{history}

---用户问题---
{question}
```

#### 3.5.4 问答权限

- 用户仅能查询自己有查看及以上权限的知识库
- 请求时校验知识库权限，无权限返回 403
- 检索时 Chroma 过滤条件包含知识库 ID 白名单

---

### 3.6 对话历史

#### 3.6.1 数据模型

```
ChatSession (对话会话)
├── id
├── user_id           → 用户
├── title             → 自动生成（取首条消息摘要）
├── knowledge_base_ids → 关联知识库（JSON 数组）
├── created_at
└── updated_at

ChatMessage (对话消息)
├── id
├── session_id        → 对话会话
├── role              → user / assistant
├── content           → 消息内容
├── sources           → 引用来源（JSON，仅 assistant 消息）
├── model_name        → 使用的 LLM 标识
├── token_usage       → token 消耗统计
├── duration_ms       → 响应耗时
└── created_at
```

#### 3.6.2 功能列表

| 功能 | 说明 |
|------|------|
| 对话列表 | 按时间倒序展示，支持搜索标题 |
| 续问 | 点击历史对话进入，可继续追问 |
| 删除对话 | 删除会话及其全部消息 |
| 导出对话 | 导出为 Markdown 文件 |

> **对话历史永久保留**，不设自动过期清理策略。用户可手动删除不需要的对话。

---

## 4. 非功能需求

### 4.1 性能

| 指标 | 要求 |
|------|------|
| 文档上传 | 单文件 ≤ 100MB，批量 ≤ 20 个 |
| 问答首 token 延迟 | ≤ 2s（不含 LLM 推理时间） |
| 并发问答 | 支持 50 并发（可水平扩展） |
| 文档索引速度 | 单个 10 页 PDF ≤ 30s 完成 |

### 4.2 安全

| 项目 | 要求 |
|------|------|
| 传输加密 | 全站 HTTPS |
| 认证 | OIDC + JWT Access Token（短期）+ Refresh Token |
| 权限校验 | 后端每个接口校验，前端做展示级控制 |
| 数据隔离 | 不同知识库向量数据按 collection 隔离 |
| 审计日志 | 记录关键操作（登录、文档上传/删除、知识库创建/删除） |
| API Key 存储 | LLM API Key 加密存储，不明文落库 |

### 4.3 可用性

| 项目 | 要求 |
|------|------|
| 浏览器支持 | Chrome ≥ 100、Edge ≥ 100、Firefox ≥ 100 |
| 响应式 | 适配 ≥ 1280px 宽度，移动端暂不强求 |
| 国际化 | 预留 i18n 接口，首版仅中文 |
| 错误处理 | 前端统一 Toast 提示，后端统一错误响应格式 |

### 4.4 可运维性

| 项目 | 要求 |
|------|------|
| 日志 | 结构化日志，区分 access / error / business |
| 健康检查 | /health 端点，检查 DB / Chroma / LLM API 连通性 |
| 配置管理 | 环境变量 + .env 文件，敏感配置不入代码仓库 |
| 数据库迁移 | Alembic 管理，版本可追溯 |

---

## 5. API 设计概要

### 5.1 统一响应格式

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

### 5.2 核心 API 列表

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| **认证** | GET | /api/auth/login | 重定向至 OIDC 登录 |
| | GET | /api/auth/callback | OIDC 回调 |
| | POST | /api/auth/refresh | 刷新 Token |
| | POST | /api/auth/logout | 登出 |
| **用户** | GET | /api/users | 用户列表（管理员） |
| | PATCH | /api/users/{id} | 更新用户状态/角色 |
| **团队** | GET | /api/teams | 团队列表 |
| | POST | /api/teams | 创建团队 |
| | PATCH | /api/teams/{id} | 编辑团队 |
| | DELETE | /api/teams/{id} | 删除团队 |
| | POST | /api/teams/{id}/members | 添加团队成员 |
| | DELETE | /api/teams/{id}/members/{user_id} | 移除成员 |
| **知识库** | GET | /api/knowledge-bases | 知识库列表 |
| | POST | /api/knowledge-bases | 创建知识库 |
| | GET | /api/knowledge-bases/{id} | 知识库详情 |
| | PATCH | /api/knowledge-bases/{id} | 编辑知识库 |
| | DELETE | /api/knowledge-bases/{id} | 删除知识库 |
| | POST | /api/knowledge-bases/{id}/reindex | 重新索引 |
| | GET | /api/knowledge-bases/{id}/members | 成员列表 |
| | POST | /api/knowledge-bases/{id}/members | 添加成员 |
| | DELETE | /api/knowledge-bases/{id}/members/{user_id} | 移除成员 |
| **文档** | GET | /api/knowledge-bases/{kb_id}/documents | 文档列表 |
| | POST | /api/knowledge-bases/{kb_id}/documents/upload | 上传文档 |
| | GET | /api/documents/{id} | 文档详情 |
| | DELETE | /api/documents/{id} | 删除文档 |
| | POST | /api/documents/{id}/reindex | 重新索引 |
| | GET | /api/documents/{id}/chunks | 分块预览 |
| | GET | /api/documents/{id}/download | 下载原始文件 |
| **问答** | POST | /api/chat/sessions | 创建对话 |
| | GET | /api/chat/sessions | 对话列表 |
| | GET | /api/chat/sessions/{id} | 对话详情（含消息） |
| | DELETE | /api/chat/sessions/{id} | 删除对话 |
| | POST | /api/chat/sessions/{id}/messages | 发送消息（SSE 响应） |
| | GET | /api/chat/sessions/{id}/export | 导出对话 |
| **概览** | GET | /api/dashboard/stats | 统计数据 |
| | GET | /api/dashboard/trends | 趋势数据 |
| **系统** | GET | /api/system/config | 获取配置（管理员） |
| | PUT | /api/system/config | 更新配置（管理员） |
| | GET | /health | 健康检查 |

---

## 6. 数据模型

### 6.1 ER 关系概览

```
User ──┬──< TeamMember >── Team
       │                      │
       │                      └──< KnowledgeBase
       │                              │
       ├──< KBMember >── KnowledgeBase │
       │                      ┌───────┘
       │                      │
       │                  Document
       │                      │
       └──< ChatSession      └──< DocumentChunk (Chroma)
                │
                └──< ChatMessage
```

### 6.2 核心表结构

#### users

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| username | varchar(64) | UNIQUE, NOT NULL | |
| email | varchar(255) | UNIQUE | |
| display_name | varchar(128) | | |
| avatar_url | text | | |
| auth_source | varchar(16) | NOT NULL | oidc / local |
| auth_provider_id | varchar(255) | | OIDC sub |
| system_role | varchar(16) | NOT NULL, DEFAULT 'member' | admin / member |
| status | varchar(16) | NOT NULL, DEFAULT 'active' | active / disabled |
| last_login_at | timestamptz | | |
| created_at | timestamptz | NOT NULL | |
| updated_at | timestamptz | NOT NULL | |

#### teams

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| name | varchar(128) | UNIQUE, NOT NULL | |
| description | text | | |
| created_by | UUID | FK → users | |
| created_at | timestamptz | NOT NULL | |
| updated_at | timestamptz | NOT NULL | |

#### team_members

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| team_id | UUID | FK → teams, NOT NULL | |
| user_id | UUID | FK → users, NOT NULL | |
| role | varchar(16) | NOT NULL, DEFAULT 'member' | admin / member |
| created_at | timestamptz | NOT NULL | |
| **UNIQUE** | | (team_id, user_id) | |

#### knowledge_bases

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| name | varchar(128) | NOT NULL | 同团队内唯一 |
| description | text | | |
| icon | varchar(32) | | |
| color | varchar(16) | | |
| team_id | UUID | FK → teams, NOT NULL | |
| embedding_model | varchar(128) | NOT NULL | 默认 Qwen/Qwen3-Embedding-8B |
| chunk_config | jsonb | NOT NULL | {"chunk_size":512,"chunk_overlap":64} |
| retrieval_config | jsonb | NOT NULL | {"top_k":5,"score_threshold":0.7} |
| prompt_template | text | | 自定义 Prompt，空则用默认 |
| status | varchar(16) | NOT NULL, DEFAULT 'active' | active / archived |
| created_by | UUID | FK → users | |
| created_at | timestamptz | NOT NULL | |
| updated_at | timestamptz | NOT NULL | |

#### kb_members

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| knowledge_base_id | UUID | FK → knowledge_bases, NOT NULL | |
| user_id | UUID | FK → users, NOT NULL | |
| role | varchar(16) | NOT NULL, DEFAULT 'viewer' | admin / editor / viewer |
| created_at | timestamptz | NOT NULL | |
| **UNIQUE** | | (knowledge_base_id, user_id) | |

#### documents

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| knowledge_base_id | UUID | FK → knowledge_bases, NOT NULL | |
| file_name | varchar(512) | NOT NULL | |
| file_size | bigint | NOT NULL | |
| file_type | varchar(64) | NOT NULL | MIME type |
| storage_key | varchar(512) | NOT NULL | MinIO/本地路径 |
| chunk_count | integer | DEFAULT 0 | |
| status | varchar(16) | NOT NULL, DEFAULT 'pending' | pending/indexing/indexed/failed |
| error_message | text | | |
| uploaded_by | UUID | FK → users | |
| created_at | timestamptz | NOT NULL | |
| updated_at | timestamptz | NOT NULL | |

#### chat_sessions

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| user_id | UUID | FK → users, NOT NULL | |
| title | varchar(256) | | 自动生成 |
| knowledge_base_ids | jsonb | | ["uuid1","uuid2"] |
| created_at | timestamptz | NOT NULL | |
| updated_at | timestamptz | NOT NULL | |

#### chat_messages

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| session_id | UUID | FK → chat_sessions, NOT NULL | |
| role | varchar(16) | NOT NULL | user / assistant |
| content | text | NOT NULL | |
| sources | jsonb | | 引用来源 |
| model_name | varchar(64) | | |
| token_usage | jsonb | | {"prompt":0,"completion":0,"total":0} |
| duration_ms | integer | | |
| created_at | timestamptz | NOT NULL | |

#### audit_logs

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | |
| user_id | UUID | FK → users | |
| action | varchar(64) | NOT NULL | 如 document.upload, kb.delete |
| target_type | varchar(32) | | 如 knowledge_base, document |
| target_id | UUID | | |
| detail | jsonb | | 附加信息 |
| ip_address | varchar(45) | | |
| created_at | timestamptz | NOT NULL | |

---

## 7. 项目结构（参考）

### 7.1 后端目录结构

```
backend/
├── app/
│   ├── main.py                  # FastAPI 入口
│   ├── core/
│   │   ├── config.py            # 配置管理
│   │   ├── security.py          # JWT / OIDC
│   │   └── dependencies.py      # 依赖注入
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── teams.py
│   │   │   ├── knowledge_bases.py
│   │   │   ├── documents.py
│   │   │   ├── chat.py
│   │   │   └── dashboard.py
│   │   └── deps.py              # 公共依赖
│   ├── models/                  # SQLAlchemy 模型
│   ├── schemas/                 # Pydantic Schema
│   ├── services/                # 业务逻辑
│   │   ├── rag/
│   │   │   ├── chain.py         # LangChain RAG Chain
│   │   │   ├── loaders.py       # 文档加载器
│   │   │   ├── splitters.py     # 分块策略
│   │   │   └── prompts.py       # Prompt 模板
│   │   └── ...
│   ├── repositories/            # 数据访问层
│   └── tasks/                   # Celery 异步任务
│       └── document.py
├── migrations/                  # Alembic 迁移
├── tests/
├── pyproject.toml
└── .env.example
```

### 7.2 前端目录结构

```
frontend/
├── src/
│   ├── main.ts
│   ├── App.vue
│   ├── router/
│   ├── stores/                  # Pinia
│   ├── api/                     # API 请求封装
│   ├── components/
│   │   └── ui/                  # shadcn-vue 组件
│   ├── views/
│   │   ├── Dashboard.vue
│   │   ├── KnowledgeBases.vue
│   │   ├── Documents.vue
│   │   ├── Users.vue
│   │   ├── Chat.vue
│   │   └── History.vue
│   ├── composables/             # 组合式函数
│   ├── lib/                     # 工具函数
│   └── assets/
├── package.json
└── vite.config.ts
```

---

## 8. 部署方案

### 8.1 开发环境

```bash
# Docker Compose 一键启动
docker compose up -d
```

**docker-compose.yml 核心服务：**

| 服务 | 镜像 | 端口 |
|------|------|------|
| backend | 自建 | 8000 |
| frontend | 自建 / nginx | 3000 |
| postgres | postgres:16 | 5432 |
| redis | redis:7-alpine | 6379 |
| chroma | chromadb/chroma | 8001 |
| minio | minio/minio | 9000 |

### 8.2 生产部署建议

- 后端：Gunicorn + Uvicorn workers，2+ 实例水平扩展
- Celery Worker：独立部署，按需扩缩
- PostgreSQL：主从或云托管 RDS
- Chroma：单节点即可满足中小规模，大规模考虑 Milvus 迁移
- MinIO：生产环境替换为 OSS/S3
- Nginx：反向代理 + SSL 终止

---

## 9. 里程碑规划（建议）

| 阶段 | 内容 | 交付物 |
|------|------|--------|
| P0 - 骨架 | 项目脚手架、数据库建模、OIDC 登录、基础 CRUD | 可登录的空壳系统 |
| P1 - 知识库核心 | 文档上传/解析/分块/向量化、知识库 CRUD、Chroma 集成 | 可上传文档并检索 |
| P2 - 问答核心 | RAG Chain、SSE 流式问答、来源引用、对话历史 | 完整问答闭环 |
| P3 - 权限与团队 | RBAC 权限校验、团队成员管理、权限隔离 | 多团队安全隔离 |
| P4 - 数据概览 | 统计接口、前端概览页 | 运营可视化 |
| P5 - 打磨 | 审计日志、错误处理、性能优化、部署文档 | 生产就绪 |
