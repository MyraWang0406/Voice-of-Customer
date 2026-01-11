import { rmSync, cpSync, existsSync } from 'fs';
import { join } from 'path';

const frontendDist = join(process.cwd(), 'frontend', 'dist');
const rootDist = join(process.cwd(), 'dist');

try {
  // 检查 frontend/dist 是否存在
  if (!existsSync(frontendDist)) {
    throw new Error(`frontend/dist directory not found at ${frontendDist}`);
  }

  // 删除根目录的 dist（如果存在）
  if (existsSync(rootDist)) {
    rmSync(rootDist, { recursive: true, force: true });
    console.log('✓ Removed existing dist/ directory');
  }

  // 复制 frontend/dist 到根目录 dist
  cpSync(frontendDist, rootDist, { recursive: true });
  console.log('✓ Copied frontend/dist to dist/');

  // 验证关键文件是否存在
  const indexHtml = join(rootDist, 'index.html');
  const redirects = join(rootDist, '_redirects');

  if (!existsSync(indexHtml)) {
    throw new Error('dist/index.html not found after copy');
  }
  if (!existsSync(redirects)) {
    throw new Error('dist/_redirects not found after copy');
  }

  console.log('✓ Build completed successfully');
} catch (error) {
  console.error('❌ Build failed:', error.message);
  process.exit(1);
}

