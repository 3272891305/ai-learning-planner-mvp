import { create } from "zustand"
import type { RepositoryItem } from "@/types/search"
import type { LearningPathResponse } from "@/types/learning-path"

interface LearningBasketState {
  selectedRepositories: RepositoryItem[]
  learningPath: LearningPathResponse | null
  addRepository: (repo: RepositoryItem) => void
  removeRepository: (repoId: number) => void
  isInBasket: (repoId: number) => boolean
  clearAll: () => void
  setLearningPath: (path: LearningPathResponse) => void
}

export const useLearningBasket = create<LearningBasketState>((set, get) => ({
  selectedRepositories: [],
  learningPath: null,

  addRepository: (repo) => {
    const { selectedRepositories } = get()
    if (selectedRepositories.some((r) => r.id === repo.id)) return
    set({ selectedRepositories: [...selectedRepositories, repo] })
  },

  removeRepository: (repoId) => {
    const { selectedRepositories } = get()
    set({ selectedRepositories: selectedRepositories.filter((r) => r.id !== repoId) })
  },

  isInBasket: (repoId) => {
    return get().selectedRepositories.some((r) => r.id === repoId)
  },

  clearAll: () => {
    set({ selectedRepositories: [], learningPath: null })
  },

  setLearningPath: (path) => {
    set({ learningPath: path })
  },
}))
