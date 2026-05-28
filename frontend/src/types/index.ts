export interface KnowledgeBase {
  id: string
  name: string
  description: string
  document_count: number
  member_count?: number
  embedding_model: string
  status?: 'active' | 'archived'
  created_at: string
  updated_at?: string
}

export interface KnowledgeBaseForm {
  name: string
  description: string
  embedding_model: string
}

export type DocumentStatus = 'pending' | 'indexing' | 'indexed' | 'failed'

export interface Document {
  id: string
  fileName: string
  fileSize: number
  fileType: string
  storageKey: string
  chunkCount: number
  status: DocumentStatus
  errorMessage?: string | null
  uploadedBy?: string | null
  createdAt: string
  updatedAt: string
}

export interface ChatSession {
  id: string
  userId: string
  title?: string | null
  knowledgeBaseIds?: string[] | null
  createdAt: string
  updatedAt: string
}

export interface Message {
  id?: string
  sessionId?: string
  role: 'user' | 'assistant'
  content: string
  sources?: SourceReference[]
  modelName?: string | null
  durationMs?: number | null
  createdAt?: string
}

export interface SourceReference {
  filename: string
  chunk_index?: number
  preview?: string
}

export interface DashboardStats {
  totalKnowledgeBases: number
  totalDocuments: number
  totalSessions: number
  weeklySessions: number
}

export interface DailySession {
  date: string
  count: number
}

export interface KbDocDistribution {
  name: string
  count: number
}

export interface HotQuestion {
  question: string
  count: number
}

export interface DashboardTrends {
  dailySessions: DailySession[]
  kbDocumentDistribution: KbDocDistribution[]
  hotQuestions: HotQuestion[]
}

export type UserStatus = 'active' | 'disabled'

export interface User {
  id: string
  username: string
  email?: string | null
  displayName?: string | null
  avatarUrl?: string | null
  authSource: 'local' | 'oidc' | 'ldap'
  systemRole: 'admin' | 'member'
  status: UserStatus
  lastLoginAt?: string | null
  createdAt: string
  updatedAt: string
}

export interface UserUpdateForm {
  displayName?: string | null
  systemRole?: 'admin' | 'member'
  status?: UserStatus
}

export interface Team {
  id: string
  name: string
  description?: string | null
  createdBy?: string | null
  memberCount?: number
  kbCount?: number
  createdAt: string
  updatedAt: string
}

export interface TeamForm {
  name: string
  description?: string
}

export interface TeamMember {
  id: string
  teamId: string
  userId: string
  role: string
  createdAt: string
}

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}
