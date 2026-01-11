// src/components/dashboard/AIAnalysisDisplay.tsx
import { CheckCircleIcon, ExclamationTriangleIcon, LightBulbIcon, RocketLaunchIcon, SparklesIcon } from '@heroicons/react/24/outline'
import type { AIAnalysisResult } from '../../types/aiAnalysis'

interface AIAnalysisDisplayProps {
  result: AIAnalysisResult
  cacheUsage?: string
}

export default function AIAnalysisDisplay({ result, cacheUsage }: AIAnalysisDisplayProps) {
  return (
    <div className="mt-5 space-y-4">
      {/* 标题和缓存信息 */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-2">
        <h4 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
          <SparklesIcon className="h-4 w-4 text-sky-600" />
          AI 分析结果
        </h4>
        {cacheUsage && (
          <span className="text-[10px] text-slate-500 bg-slate-100 px-2 py-1 rounded">
            {cacheUsage}
          </span>
        )}
      </div>

      {/* 核心关注点 */}
      <div className="rounded-lg bg-blue-50 border border-blue-100 p-3">
        <div className="flex items-start gap-2">
          <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-blue-500 text-white">
            <span className="text-[10px] font-bold">核</span>
          </div>
          <div className="flex-1">
            <h5 className="text-xs font-semibold text-blue-900 mb-1">核心关注点</h5>
            <p className="text-xs text-blue-800 leading-relaxed">{result.coreFocus}</p>
          </div>
        </div>
      </div>

      {/* 比较优势 (Highlights) */}
      {result.highlights && result.highlights.length > 0 && (
        <div className="rounded-lg bg-emerald-50 border border-emerald-100 p-3">
          <div className="flex items-center gap-2 mb-2">
            <CheckCircleIcon className="h-4 w-4 text-emerald-600" />
            <h5 className="text-xs font-semibold text-emerald-900">比较优势</h5>
          </div>
          <ul className="space-y-1.5">
            {result.highlights.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-xs text-emerald-800">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-500" />
                <span className="leading-relaxed">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 有待提高 (Lowlights) */}
      {result.lowlights && result.lowlights.length > 0 && (
        <div className="rounded-lg bg-amber-50 border border-amber-100 p-3">
          <div className="flex items-center gap-2 mb-2">
            <ExclamationTriangleIcon className="h-4 w-4 text-amber-600" />
            <h5 className="text-xs font-semibold text-amber-900">有待提高</h5>
          </div>
          <ul className="space-y-1.5">
            {result.lowlights.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-xs text-amber-800">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-500" />
                <span className="leading-relaxed">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 品类用户其他关注 */}
      {result.categoryUserConcerns && result.categoryUserConcerns.length > 0 && (
        <div className="rounded-lg bg-purple-50 border border-purple-100 p-3">
          <div className="flex items-center gap-2 mb-2">
            <LightBulbIcon className="h-4 w-4 text-purple-600" />
            <h5 className="text-xs font-semibold text-purple-900">品类用户其他关注</h5>
          </div>
          <ul className="space-y-1.5">
            {result.categoryUserConcerns.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-xs text-purple-800">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-purple-500" />
                <span className="leading-relaxed">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* GTM 后续推广建议 */}
      {result.gtm && result.gtm.length > 0 && (
        <div className="rounded-lg bg-indigo-50 border border-indigo-100 p-3">
          <div className="flex items-center gap-2 mb-2">
            <RocketLaunchIcon className="h-4 w-4 text-indigo-600" />
            <h5 className="text-xs font-semibold text-indigo-900">GTM 后续推广建议</h5>
          </div>
          <ul className="space-y-1.5">
            {result.gtm.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-xs text-indigo-800">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-indigo-500" />
                <span className="leading-relaxed">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 新产品战略定位 */}
      {result.newProductStrategy && result.newProductStrategy.length > 0 && (
        <div className="rounded-lg bg-rose-50 border border-rose-100 p-3">
          <div className="flex items-center gap-2 mb-2">
            <SparklesIcon className="h-4 w-4 text-rose-600" />
            <h5 className="text-xs font-semibold text-rose-900">新产品战略定位</h5>
            <span className="text-[10px] text-rose-600 bg-rose-100 px-1.5 py-0.5 rounded">
              市场空白
            </span>
          </div>
          <p className="text-[10px] text-rose-700 mb-2 leading-relaxed">
            用户在此垂类有需求，但市场里还没产品满足用户需求
          </p>
          <ul className="space-y-1.5">
            {result.newProductStrategy.map((item, index) => (
              <li key={index} className="flex items-start gap-2 text-xs text-rose-800">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-rose-500" />
                <span className="leading-relaxed">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

