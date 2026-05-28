# RAG Knowledge Base - Frontend

Vue 3 + TypeScript + Vite + Tailwind CSS v4

## 技术栈

- **Vue 3** - Composition API
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **Tailwind CSS v4** - CSS-in-JS 配置（无需 config 文件）
- **Pinia** - 状态管理
- **Vue Router** - 路由
- **Axios** - HTTP 客户端
- **Lucide Icons** - 图标库

## 开发

```bash
# 安装依赖
pnpm install

# 启动开发服务器
pnpm dev

# 构建生产版本
pnpm build

# 代码检查
pnpm lint

# 格式化代码
pnpm format
```

## Tailwind CSS v4 配置说明

本项目使用 Tailwind CSS v4，采用全新的 CSS 原生配置方式：

- **不再使用** `tailwind.config.js` 文件
- **不再需要** PostCSS 插件配置
- **所有配置** 在 `src/style.css` 中通过 `@theme` 指令定义

### 自定义主题

在 `src/style.css` 中定义：

```css
@theme {
  --color-primary: #1E293B;
  --color-cta: #22C55E;
  --font-family-sans: 'Inter', sans-serif;
}
```

然后在组件中使用：

```vue
<div class="bg-primary text-cta font-sans">
  <!-- 内容 -->
</div>
```

## 项目结构

```
src/
├── api/              # API 客户端
├── components/
│   ├── layout/       # 布局组件
│   └── ui/           # UI 组件
├── router/           # 路由配置
├── stores/           # Pinia 状态管理
├── views/            # 页面视图
└── style.css         # 全局样式 + Tailwind 配置
```

## 环境变量

创建 `.env` 文件：

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_OIDC_URL=http://localhost:8000/api/v1/auth/oidc
```