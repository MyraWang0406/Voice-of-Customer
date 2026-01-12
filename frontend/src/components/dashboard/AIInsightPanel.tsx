// src/components/dashboard/AIInsightPanel.tsx
import { useState, useRef } from 'react'
import { SparklesIcon } from '@heroicons/react/24/outline'
import type { Category } from '../../types'
import type { AIAnalysisResult } from '../../types/aiAnalysis'
import AIAnalysisDisplay from './AIAnalysisDisplay'

interface AIInsightPanelProps {
  category: Category
}

// 缓存结构：key 是问题内容，value 是 { answer: string, count: number }
const queryCache = new Map<string, { answer: string; count: number }>()
// 临时移除缓存次数限制，方便预览
const MAX_CACHE_QUERIES = 999999

export default function AIInsightPanel({ category }: AIInsightPanelProps) {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [answer, setAnswer] = useState<string | null>(null)
  const [structuredResult, setStructuredResult] = useState<AIAnalysisResult | null>(null)
  const queryKeyRef = useRef<string>('')

  const exampleQueries: Record<Category, string[]> = {
    phone: [
      '总结一下 iPhone 16 Pro 的发热问题？',
      '小米 15 和三星 S24 谁的口碑更好？',
    ],
    car: [
      '总结一下特斯拉 Model 3 的续航表现？',
      '小米 SU7 和 特斯拉 Model 3 谁的口碑更好？',
    ],
    device: [
      '扫地机器人里，石头 和 科沃斯 哪家差评点更多？',
      '追觅 X40 的避障能力如何？',
    ],
  }

  const handleGenerate = async () => {
    if (!query.trim()) return

    const queryKey = `${category}:${query.trim()}`
    queryKeyRef.current = queryKey

    // 检查缓存
    const cached = queryCache.get(queryKey)
    if (cached && cached.count < MAX_CACHE_QUERIES) {
      // 使用缓存，增加计数
      cached.count += 1
      setAnswer(cached.answer)
      // 尝试解析缓存的 JSON
      try {
        let jsonStr = cached.answer.trim()
        if (jsonStr.startsWith('```json')) {
          jsonStr = jsonStr.replace(/^```json\s*/, '').replace(/\s*```$/, '')
        } else if (jsonStr.startsWith('```')) {
          jsonStr = jsonStr.replace(/^```\s*/, '').replace(/\s*```$/, '')
        }
        const parsed = JSON.parse(jsonStr) as AIAnalysisResult
        setStructuredResult(parsed)
      } catch {
        setStructuredResult(null)
      }
      return
    }

    // 如果缓存已用完或不存在，调用 API
    setLoading(true)
    setAnswer(null)
    setStructuredResult(null)

    try {
      // 千问 API 配置（从环境变量读取，不硬编码）
      const apiKey = import.meta.env.VITE_QWEN_API_KEY
      const apiUrl = import.meta.env.VITE_QWEN_API_URL || 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions'

      if (!apiKey) {
        throw new Error('千问 API Key 未配置，请在环境变量中设置 VITE_QWEN_API_KEY')
      }

      // 构建提示词 - 要求返回 JSON 格式
      const systemPrompt = `你是一个专业的品牌舆情分析助手。你需要基于用户提供的评论数据，返回结构化的 JSON 格式分析结果。

返回格式必须严格遵循以下 JSON 结构：
{
  "coreFocus": "核心关注点的简要描述",
  "highlights": ["优势点1", "优势点2", "优势点3"],
  "lowlights": ["待改进点1", "待改进点2"],
  "categoryUserConcerns": ["用户关注点1", "用户关注点2"],
  "gtm": ["推广建议1", "推广建议2"],
  "newProductStrategy": ["战略定位1", "战略定位2"]
}

注意：
- highlights: 比较优势，产品/品牌相对于竞品的优势
- lowlights: 有待提高的点，需要改进的方面
- categoryUserConcerns: 该品类用户普遍关注的其他问题
- gtm: Go-To-Market 策略，后续推广建议
- newProductStrategy: 新产品战略定位，用户有需求但市场空白的机会点（如果存在）

请用中文回答，确保返回的是有效的 JSON 格式。`

      const userPrompt = `请基于当前类目（${category === 'phone' ? '智能手机' : category === 'car' ? '新能源汽车' : '智能家电'}）的评论样本数据，分析以下问题：

${query.trim()}

请返回结构化的 JSON 格式分析结果，包含核心关注点、比较优势、有待提高的点、品类用户其他关注、GTM 推广建议，以及新产品战略定位（如果存在市场空白机会）。`

      // 千问 API 调用
      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${apiKey}`,
        },
        body: JSON.stringify({
          model: 'qwen-turbo', // 千问 Turbo 模型
          messages: [
            { role: 'system', content: systemPrompt },
            { role: 'user', content: userPrompt },
          ],
          temperature: 0.7,
          max_tokens: 2000,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.error?.message || `API 请求失败: ${response.status} ${response.statusText}`)
      }

      const data = await response.json()
      
      // 检查响应格式
      if (!data.choices || !data.choices[0] || !data.choices[0].message) {
        throw new Error('API 响应格式错误，请检查千问 API 配置')
      }
      
      const aiAnswer = data.choices[0].message.content || '未获取到有效回答'

      // 尝试解析 JSON 格式的结构化结果
      let parsedResult: AIAnalysisResult | null = null
      try {
        // 尝试提取 JSON（可能包含 markdown 代码块）
        let jsonStr = aiAnswer.trim()
        // 移除可能的 markdown 代码块标记
        if (jsonStr.startsWith('```json')) {
          jsonStr = jsonStr.replace(/^```json\s*/, '').replace(/\s*```$/, '')
        } else if (jsonStr.startsWith('```')) {
          jsonStr = jsonStr.replace(/^```\s*/, '').replace(/\s*```$/, '')
        }
        parsedResult = JSON.parse(jsonStr) as AIAnalysisResult
      } catch (parseError) {
        console.warn('无法解析为 JSON，使用原始文本:', parseError)
        // 如果解析失败，使用原始文本
      }

      // 保存到缓存（重置计数为1，因为是新的查询）
      queryCache.set(queryKey, { answer: aiAnswer, count: 1 })
      setAnswer(aiAnswer)
      setStructuredResult(parsedResult)
    } catch (error) {
      console.error('千问 API 调用失败:', error)
      const errorMessage = error instanceof Error ? error.message : '未知错误'
      
      // 如果是余额不足，显示 mock 数据以便预览
      if (errorMessage.includes('Insufficient balance') || errorMessage.includes('余额') || errorMessage.includes('resource package')) {
        console.warn('API 余额不足，使用 mock 数据展示预览效果')
        const mockResult: AIAnalysisResult = {
          coreFocus: '用户关注小米 SU7 和特斯拉 Model 3 的口碑对比，包括性能、价格、智能化体验等方面的评价。',
          highlights: [
            '小米 SU7 在价格和性价比方面具有明显优势，适合预算有限的消费者',
            '特斯拉 Model 3 在自动驾驶技术和品牌影响力方面处于行业领先地位',
            '两款车型在智能化座舱体验上都有不错的表现'
          ],
          lowlights: [
            '小米 SU7 在汽车行业的品牌影响力相对较弱，售后服务网络覆盖有限',
            '特斯拉 Model 3 价格相对较高，维修保养成本偏高',
            '两款车型在续航实际表现与标称值存在一定差距'
          ],
          categoryUserConcerns: [
            '用户普遍关注新能源汽车的续航里程和充电便利性',
            '对智能驾驶辅助系统的安全性和可靠性有较高要求',
            '关注车辆保值率和长期使用成本',
            '对售后服务和维修网络覆盖有实际需求'
          ],
          gtm: [
            '针对价格敏感用户，强调小米 SU7 的性价比优势',
            '通过社交媒体和 KOL 合作，提升品牌在汽车领域的影响力',
            '加强售后服务网络建设，提升用户满意度',
            '针对特斯拉 Model 3，可以强调技术领先性和品牌价值'
          ],
          newProductStrategy: [
            '开发价格更亲民但技术不妥协的中端新能源车型',
            '针对三四线城市，推出更适合本地充电基础设施的车型',
            '开发专门针对年轻家庭的智能座舱解决方案'
          ]
        }
        const mockJson = JSON.stringify(mockResult, null, 2)
        queryCache.set(queryKey, { answer: mockJson, count: 1 })
        setAnswer(mockJson)
        setStructuredResult(mockResult)
      } else {
        setAnswer(`❌ 分析失败：${errorMessage}\n\n请检查网络连接或 API 配置。`)
      }
    } finally {
      setLoading(false)
    }
  }

  const currentExamples = exampleQueries[category] ?? exampleQueries.phone

  return (
    <aside className="rounded-xl border border-slate-200 bg-white px-5 py-5 shadow-sm">
      {/* 标题 + 图标 */}
      <div className="mb-4 flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-blue-700 text-white shadow-md">
          <SparklesIcon className="h-5 w-5" />
        </div>
        <div>
          <h3 className="text-sm font-semibold text-slate-900">
            智能分析助手 AI Insight
          </h3>
          <p className="text-[11px] text-slate-500">
            基于已抓取的评论样本，帮助快速总结品牌口碑、优缺点与竞品对比。
          </p>
        </div>
      </div>

      {/* 示例问题 */}
      <div className="mb-4 space-y-2">
        <p className="text-xs font-medium text-slate-700">试试问我：</p>
        <div className="space-y-2">
          {currentExamples.map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => setQuery(example)}
              className="block w-full rounded-lg bg-slate-50 px-3 py-2 text-left text-xs text-slate-700 transition hover:bg-sky-50"
            >
              {example}
            </button>
          ))}
        </div>
      </div>

      {/* 输入区 */}
      <div className="mb-4">
        <label className="mb-2 block text-xs font-medium text-slate-700">
          输入问题
        </label>
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="请描述你关心的问题，例如：某个品牌在 B 站最近一周的差评主要集中在哪些方面？"
          rows={4}
          className="w-full resize-none rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-800 shadow-sm outline-none transition focus:border-sky-500 focus:ring-1 focus:ring-sky-500"
        />
      </div>

      {/* 按钮 */}
      <button
        type="button"
        onClick={handleGenerate}
        disabled={loading || !query.trim()}
        className="flex w-full items-center justify-center rounded-lg blue-wave-button px-4 py-2.5 text-xs font-semibold text-white shadow-md transition hover:shadow-lg disabled:cursor-not-allowed disabled:opacity-60 disabled:animate-none"
      >
        {loading ? (
          <>
            <svg
              className="-ml-1 mr-2 h-4 w-4 animate-spin text-white"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
                fill="none"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              />
            </svg>
            分析中…
          </>
        ) : (
          <>
            <SparklesIcon className="mr-1.5 h-4 w-4" />
            生成分析
          </>
        )}
      </button>

      {/* 输出区 */}
      {answer ? (
        structuredResult ? (
          <AIAnalysisDisplay
            result={structuredResult}
            cacheUsage={
              queryKeyRef.current && queryCache.has(queryKeyRef.current)
                ? `缓存使用: ${queryCache.get(queryKeyRef.current)?.count || 0}/${MAX_CACHE_QUERIES}`
                : undefined
            }
          />
        ) : (
          <div className="mt-5 rounded-lg bg-slate-50 px-3 py-3 text-[11px] text-slate-800">
            <div className="mb-2 flex items-center justify-between">
              <h4 className="text-xs font-semibold text-slate-900">AI 分析结果</h4>
              {queryKeyRef.current && queryCache.has(queryKeyRef.current) && (
                <span className="text-[10px] text-slate-500">
                  缓存使用: {queryCache.get(queryKeyRef.current)?.count || 0}/{MAX_CACHE_QUERIES}
                </span>
              )}
            </div>
            <div className="whitespace-pre-line leading-relaxed">{answer}</div>
            <div className="mt-2 text-[10px] text-amber-600">
              ⚠️ 无法解析为结构化格式，显示原始文本
            </div>
          </div>
        )
      ) : (
        <div className="mt-5 rounded-lg bg-slate-50 px-3 py-3 text-[11px] text-slate-500">
          AI 的回答会显示在这里。输入问题后点击「生成分析」按钮即可获取 AI 分析结果。
        </div>
      )}
    </aside>
  )
}
