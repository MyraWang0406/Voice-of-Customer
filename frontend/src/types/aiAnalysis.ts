// AI 分析结果的结构化类型定义

export interface AIAnalysisResult {
  coreFocus: string // 核心关注点
  highlights: string[] // 比较优势
  lowlights: string[] // 有待提高
  categoryUserConcerns: string[] // 品类用户其他关注
  gtm: string[] // 后续推广建议
  newProductStrategy?: string[] // 新产品战略定位（可选）
}

