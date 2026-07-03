import type { RepositoryItem } from "@/types/search"
import { useLearningBasket } from "@/store/learningBasket"

interface ProjectCardProps {
  repo: RepositoryItem
}

export function ProjectCard({ repo }: ProjectCardProps) {
  const { addRepository, isInBasket } = useLearningBasket()
  const inBasket = isInBasket(repo.id)

  const updated = new Date(repo.updatedAt).toLocaleDateString("zh-CN", {
    year: "numeric",
    month: "short",
    day: "numeric",
  })

  return (
    <div className="rounded-lg border p-4 flex flex-col gap-2">
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-semibold text-lg truncate">{repo.name}</h3>
      </div>

      <p className="text-sm text-muted-foreground line-clamp-2 min-h-[2.5rem]">
        {repo.description || "暂无描述"}
      </p>

      <div className="flex items-center gap-4 text-sm mt-auto flex-wrap">
        {repo.language && (
          <span className="flex items-center gap-1">
            <span className="h-3 w-3 rounded-full bg-primary" />
            {repo.language}
          </span>
        )}

        <span className="flex items-center gap-1">★ {repo.stars.toLocaleString()}</span>

        <span className="text-muted-foreground">更新于 {updated}</span>
      </div>

      <div className="mt-2 flex gap-2">
        <a
          href={repo.githubUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="flex-1 inline-flex items-center justify-center rounded-md border border-input bg-background px-3 py-2 text-sm font-medium hover:bg-accent hover:text-accent-foreground transition-colors"
        >
          在 GitHub 中打开
        </a>
        <button
          onClick={() => addRepository(repo)}
          disabled={inBasket}
          className="flex-1 inline-flex items-center justify-center rounded-md bg-primary px-3 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-50"
        >
          {inBasket ? "已添加" : "加入学习路线"}
        </button>
      </div>
    </div>
  )
}
