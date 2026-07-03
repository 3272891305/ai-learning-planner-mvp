import type { Metadata } from "next"
import "./globals.css"
import { Providers } from "./providers"

export const metadata: Metadata = {
  title: "MVP 学习平台",
  description: "个性化学习路径生成平台",
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-CN">
      <body>
        <Providers>
          <div className="flex min-h-screen flex-col">
            <header className="border-b">
              <div className="container mx-auto flex h-16 items-center px-4">
                <a href="/" className="text-xl font-bold">MVP 学习平台</a>
                <nav className="ml-8 flex gap-6">
                  <a href="/" className="text-sm font-medium hover:underline">首页</a>
                  <a href="/learning-path" className="text-sm font-medium hover:underline">我的学习</a>
                  <a href="/search" className="text-sm font-medium hover:underline">搜索</a>
                  <a href="/profile" className="text-sm font-medium hover:underline">个人中心</a>
                </nav>
              </div>
            </header>
            <main className="flex-1">
              {children}
            </main>
            <footer className="border-t py-6">
              <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
                &copy; {new Date().getFullYear()} MVP 学习平台. 保留所有权利.
              </div>
            </footer>
          </div>
        </Providers>
      </body>
    </html>
  )
}
