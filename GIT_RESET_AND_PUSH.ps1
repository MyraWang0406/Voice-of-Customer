# ============================================
# Git 历史重置并强制推送脚本
# 执行前请确保已备份重要数据
# ============================================

Write-Host "=== Step 1: 备份当前 .git（可选）===" -ForegroundColor Yellow
# 如果需要备份，取消下面注释
# Copy-Item -Path ".git" -Destination ".git.backup" -Recurse -ErrorAction SilentlyContinue

Write-Host "`n=== Step 2: 删除 .git 目录 ===" -ForegroundColor Yellow
Remove-Item -Path ".git" -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "✓ .git 已删除" -ForegroundColor Green

Write-Host "`n=== Step 3: 重新初始化 Git ===" -ForegroundColor Yellow
git init
git branch -M main
Write-Host "✓ Git 已重新初始化，分支名为 main" -ForegroundColor Green

Write-Host "`n=== Step 4: 添加所有文件（.gitignore 已生效）===" -ForegroundColor Yellow
git add .
Write-Host "✓ 文件已添加到暂存区" -ForegroundColor Green

Write-Host "`n=== Step 5: 创建初始提交 ===" -ForegroundColor Yellow
git commit -m "Initial commit: 品牌舆情看板 - 智能终端品牌国内外产品舆情洞察"
Write-Host "✓ 初始提交已创建" -ForegroundColor Green

Write-Host "`n=== Step 6: 添加远程仓库 ===" -ForegroundColor Yellow
git remote add origin https://github.com/MyraWang0406/Auto-sentiment-copilot-V1.git
Write-Host "✓ 远程仓库已添加" -ForegroundColor Green

Write-Host "`n=== Step 7: 强制推送到 main 分支 ===" -ForegroundColor Yellow
Write-Host "⚠️  即将执行强制推送，这会覆盖远程仓库的历史！" -ForegroundColor Red
git push -u origin main --force
Write-Host "✓ 推送完成" -ForegroundColor Green

Write-Host "`n=== 验证 ===" -ForegroundColor Yellow
Write-Host "检查 Git 状态：" -ForegroundColor Cyan
git status --short

Write-Host "`n检查是否追踪了不应追踪的文件：" -ForegroundColor Cyan
git ls-files | Select-String -Pattern "output/|node_modules|dist/" | ForEach-Object { Write-Host "❌ $_" -ForegroundColor Red }
if ($LASTEXITCODE -ne 0 -or (git ls-files | Select-String -Pattern "output/|node_modules|dist/") -eq $null) {
    Write-Host "✓ 未发现 output/、node_modules/、dist/ 被追踪" -ForegroundColor Green
}

Write-Host "`n✅ 完成！" -ForegroundColor Green

