import type { SearchRequest, SearchResponse } from "@/types/search"

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export async function searchRepositories(data: SearchRequest): Promise<SearchResponse> {
  const res = await fetch(`${API_BASE}/api/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })

  const body = await res.json()

  if (!res.ok) {
    throw new Error(body.detail || "GitHub 搜索失败，请稍后重试")
  }

  if (body.code !== 0) {
    throw new Error(body.message || "GitHub 搜索失败，请稍后重试")
  }

  return body.data as SearchResponse
}
