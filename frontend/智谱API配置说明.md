# 智谱 AI API 配置说明

## 📋 当前配置

智谱 API key 已配置在代码中（作为默认值）：
- API Key: `f5ad8471880e47528ad781a439ec3cbc.satMgseAgsrhyNy8`
- API URL: `https://open.bigmodel.cn/api/paas/v4/chat/completions`
- 模型: `glm-4`

## 🔧 环境变量配置（可选）

如果你想使用环境变量（推荐用于生产环境），可以创建 `.env.local` 文件：

```bash
# 在 frontend 目录下创建 .env.local
VITE_ZHIPU_API_KEY=f5ad8471880e47528ad781a439ec3cbc.satMgseAgsrhyNy8
VITE_ZHIPU_API_URL=https://open.bigmodel.cn/api/paas/v4/chat/completions
```

**注意**：`.env.local` 文件已被 `.gitignore` 忽略，不会被提交到 Git。

## 🎯 缓存机制

- 每个问题（query）的答案会被缓存
- 每个缓存最多可以使用 **3 次**
- 超过 3 次后，会重新调用 API 获取新答案
- 缓存键格式：`{category}:{query}`

## 🚀 使用方式

1. 在 AI Insight 面板中输入问题
2. 点击「生成分析」按钮
3. 系统会：
   - 先检查缓存（如果存在且未超过3次，直接返回）
   - 如果缓存不存在或已用完，调用智谱 API
   - 显示分析结果

## ⚠️ 注意事项

1. **API 调用限制**：请遵守智谱 API 的调用频率限制
2. **网络问题**：如果 API 调用失败，会显示错误信息
3. **缓存策略**：缓存仅在当前浏览器会话中有效（刷新页面会清空）

## 🔍 调试

如果遇到问题，可以：
1. 打开浏览器开发者工具（F12）
2. 查看 Console 标签页的错误信息
3. 查看 Network 标签页的 API 请求详情
