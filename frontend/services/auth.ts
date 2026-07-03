const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
const TOKEN_KEY = "mvp_token"

function getStoredToken(): string | null {
  if (typeof window === "undefined") return null
  return localStorage.getItem(TOKEN_KEY)
}

function storeToken(token: string) {
  if (typeof window !== "undefined") {
    localStorage.setItem(TOKEN_KEY, token)
  }
}

let authPromise: Promise<void> | null = null

export async function initAnonymousAuth(): Promise<void> {
  if (authPromise) return authPromise

  authPromise = (async () => {
    const existingToken = getStoredToken()
    const headers: Record<string, string> = { "Content-Type": "application/json" }
    if (existingToken) {
      headers["X-User-Token"] = existingToken
    }

    try {
      const res = await fetch(`${API_BASE}/auth/anonymous`, {
        method: "POST",
        headers,
      })
      if (res.ok) {
        const body = await res.json()
        if (body.data?.token) {
          storeToken(body.data.token)
        }
      }
    } catch (e) {
      console.warn("Anonymous auth error:", e)
    }
  })()

  return authPromise
}

export function getAuthHeaders(): Record<string, string> {
  const token = getStoredToken()
  if (!token) return {}
  return { "X-User-Token": token }
}
