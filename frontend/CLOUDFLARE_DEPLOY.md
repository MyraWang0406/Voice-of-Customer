# Cloudflare Pages 部署指南

## 为什么不能用 GitHub Pages？

GitHub Pages **不支持**：
1. **服务器端路由**：React SPA 需要所有路由都重定向到 `index.html`，GitHub Pages 只支持静态文件
2. **构建过程**：GitHub Pages 只能托管静态文件，不能执行 `npm run build`
3. **SPA 路由**：访问 `/dashboard` 会返回 404，而不是 `index.html`

**Cloudflare Pages 的优势**：
- ✅ 支持自动构建（从 GitHub）
- ✅ 支持 SPA 路由重定向（通过 `_redirects` 文件）
- ✅ 免费且快速
- ✅ 支持环境变量

---

## 方式一：GitHub 自动部署（推荐）

### 步骤 1：在 Cloudflare Dashboard 连接 GitHub

1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/)
2. 进入 **Pages** → **Create a project**
3. 选择 **Connect to Git**
4. 授权 GitHub，选择仓库：`MyraWang0406/Auto-sentiment-copilot-V1`

### 步骤 2：配置构建设置

在 Cloudflare Pages 配置页面填写：

```
Framework preset: Vite
Build command: cd frontend && npm run build
Build output directory: frontend/dist
Root directory: / (留空或填 `/`)
Node version: 18
```

**或者使用环境变量方式**（推荐）：
```
Build command: npm run build
Build output directory: dist
Root directory: frontend
```

### 步骤 3：添加环境变量（可选）

如果需要配置智谱 API Key：
- 在 Cloudflare Pages 项目设置中，添加环境变量：
  - `VITE_ZHIPU_API_URL` = `https://open.bigmodel.cn/api/paas/v4/chat/completions`
  - `VITE_ZHIPU_API_KEY` = `你的 API Key`（如果不想硬编码）

### 步骤 4：部署

- 每次 `git push` 到 `main` 分支，Cloudflare 会自动：
  1. 检测到新的 commit
  2. 运行 `npm install`（在 `frontend/` 目录）
  3. 运行 `npm run build`
  4. 部署 `dist/` 目录
  5. 生成预览链接

---

## 方式二：手动上传（快速测试）

### 步骤 1：本地构建

```powershell
cd frontend
npm install
npm run build
```

### 步骤 2：上传到 Cloudflare Pages

1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/)
2. 进入 **Pages** → **Create a project** → **Upload assets**
3. 选择 `frontend/dist` 目录（或打包成 zip）
4. 上传并部署

**注意**：手动上传需要每次更新都重新上传，不推荐用于生产环境。

---

## 验证部署

部署成功后，你会得到：
- **生产环境 URL**：`https://你的项目名.pages.dev`
- **预览 URL**：每次 push 都会生成新的预览链接

### 测试路由

访问以下 URL 应该都能正常显示（不会 404）：
- `https://你的项目名.pages.dev/`
- `https://你的项目名.pages.dev/dashboard`（如果有这个路由）

---

## 常见问题

### Q: 为什么需要 `_redirects` 文件？

A: React SPA 使用客户端路由，所有路径都应该返回 `index.html`，让 React Router 处理路由。`_redirects` 文件告诉 Cloudflare Pages 将所有请求重定向到 `index.html`。

### Q: 构建失败怎么办？

A: 检查 Cloudflare Pages 的构建日志：
1. 进入项目 → **Deployments**
2. 点击失败的部署 → 查看 **Build logs**
3. 常见问题：
   - Node 版本不匹配 → 设置 Node version 为 18
   - 依赖安装失败 → 检查 `package.json`
   - 构建命令错误 → 确认 `Build command` 和 `Output directory`

### Q: 如何更新部署？

A: 
- **自动部署**：直接 `git push`，Cloudflare 会自动构建和部署
- **手动部署**：重新上传 `dist/` 目录

---

## 部署检查清单

- [ ] `frontend/_redirects` 文件已创建
- [ ] `frontend/package.json` 中有 `build` 脚本
- [ ] `frontend/dist/` 目录可以正常构建
- [ ] Cloudflare Pages 项目已创建并连接 GitHub
- [ ] 构建设置已正确配置（Build command、Output directory）
- [ ] 环境变量已配置（如果需要）
- [ ] 首次部署成功
- [ ] 预览链接可以正常访问

