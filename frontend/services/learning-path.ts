import type { RepositoryBrief, LearningPathResponse, LearningPathListItem } from "@/types/learning-path"
import { getAuthHeaders } from "@/services/auth"

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export async function generateLearningPath(
  repositories: RepositoryBrief[]
): Promise<LearningPathResponse> {
  const res = await fetch(`${API_BASE}/api/learning-path`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...getAuthHeaders() },
    body: JSON.stringify({ repositories }),
  })

  const body = await res.json()

  if (!res.ok) {
    throw new Error(body.detail || "学习路线生成失败")
  }

  if (body.code !== 0) {
    throw new Error(body.message || "学习路线生成失败")
  }

  return body.data as LearningPathResponse
}

export async function fetchLearningPaths(): Promise<LearningPathListItem[]> {
  const res = await fetch(`${API_BASE}/api/learning-paths`, {
    headers: getAuthHeaders(),
  })
  const body = await res.json()
  if (body.code !== 0) return []
  return body.data as LearningPathListItem[]
}

export async function fetchLearningPathById(id: number): Promise<LearningPathResponse> {
  const res = await fetch(`${API_BASE}/api/learning-path/${id}`, {
    headers: getAuthHeaders(),
  })
  const body = await res.json()

  if (!res.ok) {
    throw new Error(body.detail || "学习路线不存在")
  }
  if (body.code !== 0) {
    throw new Error(body.message || "学习路线不存在")
  }
  return body.data as LearningPathResponse
}
