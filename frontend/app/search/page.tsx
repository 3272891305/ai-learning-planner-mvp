"use client"

import { useState } from "react"
import { searchRepositories } from "@/services/search"
import { ProjectCard } from "@/components/ProjectCard"
import { LearningBasket } from "@/components/LearningBasket"
import type { RepositoryItem } from "@/types/search"

export default function SearchPage() {
  const [keyword, setKeyword] = useState("")
  const [repos, setRepos] = useState<RepositoryItem[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  const handleSearch = async () => {
    const trimmed = keyword.trim()
    if (!trimmed) {
      setError("请输入关键词")
      return
    }

    setLoading(true)
    setError("")
    setRepos([])

    try {
      const result = await searchRepositories({ keyword: trimmed })
      setRepos(result.repositories)
      if (result.repositories.length === 0) {
        setError("未找到符合条件的项目")
      }
    } catch (e) {
      if (e instanceof TypeError && e.message === "Failed to fetch") {
        setError("网络连接异常")
      } else {
        setError(e instanceof Error ? e.message : "GitHub 搜索失败，请稍后重试")
      }
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      handleSearch()
    }
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">搜索 GitHub 项目</h1>

      <div className="flex gap-3 mb-8">
        <input
          type="text"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="输入关键词搜索项目..."
          className="flex-1 rounded-md border border-input bg-background px-4 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        />
        <button
          onClick={handleSearch}
          disabled={loading}
          className="rounded-md bg-primary px-6 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-50"
        >
          {loading ? "搜索中..." : "搜索"}
        </button>
      </div>

      <div className="flex gap-6">
        <div className="flex-1 min-w-0">
          {loading && (
            <div className="flex items-center justify-center py-16">
              <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
            </div>
          )}

          {error && !loading && (
            <p className="text-center text-destructive py-16">{error}</p>
          )}

          {!loading && repos.length > 0 && (
            <div className="grid gap-4 sm:grid-cols-2">
              {repos.map((repo) => (
                <ProjectCard key={repo.id} repo={repo} />
              ))}
            </div>
          )}
        </div>

        <aside className="w-80 shrink-0 hidden lg:block">
          <div className="sticky top-8 h-[calc(100vh-6rem)]">
            <LearningBasket />
          </div>
        </aside>
      </div>
    </div>
  )
}
