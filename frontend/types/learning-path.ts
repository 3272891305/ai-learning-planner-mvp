export interface RepositoryBrief {
  id: number
  name: string
  description?: string | null
  language?: string | null
  stars?: number
  updatedAt?: string
  githubUrl?: string
}

export interface Stage {
  name: string
  description: string
  repositories: string[]
}

export interface LearningPathResponse {
  id?: number
  title: string
  stages: Stage[]
}

export interface LearningPathListItem {
  id: number
  title: string
  createdAt: string
  status: string
}
