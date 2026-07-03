"use client"

import { useEffect, useState, Suspense } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { useLearningBasket } from "@/store/learningBasket"
import { fetchLearningPaths, fetchLearningPathById } from "@/services/learning-path"
import type { LearningPathResponse, LearningPathListItem } from "@/types/learning-path"

function LearningPathDetail({ lp, onBack }: { lp: LearningPathResponse; onBack: () => void }) {
  return (
    <div>
      <button
        onClick={onBack}
        className="mb-6 text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        &larr; 返回列表
      </button>

      <h1 className="text-3xl font-bold mb-8">{lp.title}</h1>

      <div className="space-y-6">
        {lp.stages.map((stage, idx) => (
          <div key={idx} className="rounded-lg border p-6">
            <div className="flex items-center gap-3 mb-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-sm font-medium text-primary-foreground">
                {idx + 1}
              </span>
              <h2 className="text-xl font-semibold">{stage.name}</h2>
            </div>
            <p className="text-sm text-muted-foreground ml-11 mb-4">{stage.description}</p>

            <ul className="ml-11 space-y-2">
              {stage.repositories.map((repo, i) => (
                <li key={i} className="text-sm">
                  {repo}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>
  )
}

function LearningPathContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const pathId = searchParams.get("id")
  const { learningPath: zustandPath } = useLearningBasket()

  const [detail, setDetail] = useState<LearningPathResponse | null>(null)
  const [list, setList] = useState<LearningPathListItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!pathId) {
      setLoading(false)
      return
    }
    const id = parseInt(pathId, 10)
    if (isNaN(id)) {
      setLoading(false)
      return
    }
    fetchLearningPathById(id)
      .then(setDetail)
      .catch(() => setDetail(null))
      .finally(() => setLoading(false))
  }, [pathId])

  const showList = !pathId && !zustandPath

  useEffect(() => {
    if (showList) {
      fetchLearningPaths().then(setList)
    }
  }, [showList])

  if (pathId) {
    if (loading) {
      return (
        <div className="container mx-auto px-4 py-16 text-center">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent mx-auto" />
        </div>
      )
    }
    if (!detail) {
      return (
        <div className="container mx-auto px-4 py-16 text-center">
          <h1 className="text-3xl font-bold mb-4">学习路线不存在</h1>
          <button onClick={() => router.push("/learning-path")} className="text-primary hover:underline">
            返回列表
          </button>
        </div>
      )
    }
    return (
      <div className="container mx-auto px-4 py-8">
        <LearningPathDetail lp={detail} onBack={() => router.push("/learning-path")} />
      </div>
    )
  }

  if (zustandPath) {
    return (
      <div className="container mx-auto px-4 py-8">
        <LearningPathDetail lp={zustandPath} onBack={() => router.push("/search")} />
      </div>
    )
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">我的学习</h1>

      {list.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-muted-foreground mb-8">还没有生成学习路线，先去搜索项目吧。</p>
          <button
            onClick={() => router.push("/search")}
            className="rounded-md bg-primary px-6 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
          >
            去搜索项目
          </button>
        </div>
      ) : (
        <div className="space-y-3">
          {list.map((item) => (
            <div
              key={item.id}
              onClick={() => router.push(`/learning-path?id=${item.id}`)}
              className="rounded-lg border p-4 cursor-pointer hover:bg-accent transition-colors"
            >
              <h2 className="font-semibold">{item.title}</h2>
              <p className="text-sm text-muted-foreground mt-1">
                {new Date(item.createdAt).toLocaleDateString("zh-CN")} &middot; {item.status}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function LearningPathPage() {
  return (
    <Suspense fallback={
      <div className="container mx-auto px-4 py-16 text-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent mx-auto" />
      </div>
    }>
      <LearningPathContent />
    </Suspense>
  )
}
