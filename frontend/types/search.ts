export interface SearchRequest {
  keyword: string
}

export interface RepositoryItem {
  id: number
  name: string
  owner: string
  description: string | null
  language: string | null
  stars: number
  updatedAt: string
  githubUrl: string
}

export interface SearchResponse {
  total: number
  repositories: RepositoryItem[]
}
