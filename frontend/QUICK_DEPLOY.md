# Cloudflare Pages 快速部署指南

## 🚀 为什么不能用 GitHub Pages？

**GitHub Pages 的限制：**
- ❌ 不支持 SPA（单页应用）路由重定向
- ❌ 不能执行构建命令（`npm run build`）
- ❌ 只能托管纯静态文件

**Cloudflare Pages 的优势：**
- ✅ 自动从 GitHub 构建和部署
- ✅ 支持 SPA 路由（通过 `_redirects` 文件）
- ✅ 免费、快速、全球 CDN
- ✅ 每次 push 自动生成预览链接

---

## 📋 部署步骤（GitHub 自动部署）

### 1. 在 Cloudflare Dashboard 创建项目

1. 访问：https://dash.cloudflare.com/
2. 左侧菜单 → **Pages** → **Create a project**
3. 选择 **Connect to Git**
4. 授权 GitHub，选择仓库：`MyraWang0406/Auto-sentiment-copilot-V1`

### 2. 配置构建设置

在 Cloudflare Pages 配置页面填写：

```
Framework preset: Vite
Build command: cd frontend && npm run build
Build output directory: frontend/dist
Root directory: / (留空)
Node version: 18
```

**或者更简单的方式**（推荐）：
```
Build command: npm run build
Build output directory: dist
Root directory: frontend
```

### 3. 部署

点击 **Save and Deploy**，Cloudflare 会：
1. 自动检测到你的 GitHub 仓库
2. 运行 `npm install`（在 `frontend/` 目录）
3. 运行 `npm run build`
4. 部署 `dist/` 目录
5. 生成预览链接

---

## 🔄 自动部署流程

**每次 `git push` 后：**
1. Cloudflare 自动检测到新的 commit
2. 触发构建流程
3. 生成新的预览链接（在 Deployments 页面）
4. 生产环境自动更新（如果配置了）

**查看部署状态：**
- 进入 Cloudflare Pages 项目 → **Deployments**
- 可以看到每次部署的状态和预览链接

---

## 📝 手动部署（快速测试）

如果需要快速测试，可以手动上传：

```powershell
# 1. 构建项目
cd frontend
npm install
npm run build

# 2. 在 Cloudflare Dashboard：
#    Pages → Create a project → Upload assets
#    选择 frontend/dist 目录（或打包成 zip）
```

---

## ✅ 验证清单

- [ ] `frontend/_redirects` 文件已存在
- [ ] `frontend/package.json` 中有 `build` 脚本
- [ ] Cloudflare Pages 项目已创建
- [ ] 构建设置已配置（Build command、Output directory）
- [ ] 首次部署成功
- [ ] 预览链接可以访问

---

## 🔗 相关文档

详细说明请查看：`frontend/CLOUDFLARE_DEPLOY.md`

