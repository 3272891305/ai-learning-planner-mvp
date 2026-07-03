"use client"

import { useState } from "react"
import { useLearningBasket } from "@/store/learningBasket"
import { useRouter } from "next/navigation"
import { generateLearningPath } from "@/services/learning-path"

export function LearningBasket() {
  const { selectedRepositories, removeRepository, setLearningPath } = useLearningBasket()
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const count = selectedRepositories.length
  const canGenerate = count >= 2

  const handleGenerate = async () => {
    setLoading(true)
    setError("")

    try {
      const repos = selectedRepositories.map((r) => ({ id: r.id, name: r.name, description: r.description, language: r.language, stars: r.stars, updatedAt: r.updatedAt, githubUrl: r.githubUrl }))
      const result = await generateLearningPath(repos)
      setLearningPath(result)
      // Navigate to the persisted learning path by id if available, else fallback
      router.push(result.id ? `/learning-path?id=${result.id}` : "/learning-path")
    } catch (e) {
      setError(e instanceof Error ? e.message : "学习路线生成失败")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="rounded-lg border bg-card text-card-foreground flex flex-col h-full">
      <div className="p-4 border-b">
        <h2 className="font-semibold text-lg">学习篮</h2>
        <p className="text-sm text-muted-foreground mt-1">
          已选择 {count} 个仓库
        </p>
      </div>

      <div className="flex-1 overflow-auto p-4 space-y-2">
        {count === 0 ? (
          <p className="text-sm text-muted-foreground text-center py-8">
            点击仓库的「加入学习路线」按钮开始选择
          </p>
        ) : (
          selectedRepositories.map((repo) => (
            <div
              key={repo.id}
              className="flex items-center justify-between gap-2 rounded-md border p-2 text-sm"
            >
              <span className="truncate flex-1">{repo.name}</span>
              <button
                onClick={() => removeRepository(repo.id)}
                className="shrink-0 text-muted-foreground hover:text-destructive transition-colors text-lg leading-none px-1"
                title="移除"
              >
                &times;
              </button>
            </div>
          ))
        )}
      </div>

      <div className="p-4 border-t space-y-2">
        {error && (
          <p className="text-sm text-destructive text-center">{error}</p>
        )}
        <button
          onClick={handleGenerate}
          disabled={!canGenerate || loading}
          className="w-full rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-50"
        >
          {loading
            ? "生成中..."
            : canGenerate
              ? "生成学习路线"
              : `至少选择 2 个仓库 (已选 ${count})`}
        </button>
      </div>
    </div>
  )
}
