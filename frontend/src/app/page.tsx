import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Brain, Lightbulb, Target, Zap } from "lucide-react";
import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="container sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container flex h-16 items-center justify-between">
          <div className="flex items-center space-x-2">
            <Brain className="h-8 w-8 text-primary" />
            <span className="text-xl font-bold">ReMind</span>
          </div>
          <nav className="flex items-center space-x-4">
            <Button variant="ghost">功能</Button>
            <Button variant="ghost">文档</Button>
            <Button>开始使用</Button>
          </nav>
        </div>
      </header>

      {/* Hero Section */}
      <section className="container flex flex-col items-center justify-center py-20 text-center">
        <div className="mx-auto max-w-[980px] space-y-6">
          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl lg:text-7xl">
            AI驱动的智能知识管理
            <span className="block text-primary">与提醒系统</span>
          </h1>
          <p className="mx-auto max-w-[700px] text-lg text-muted-foreground sm:text-xl">
            ReMind 利用先进的AI技术，帮助您组织知识、管理任务，并提供智能提醒，让您的工作和生活更加高效。
          </p>
          <div className="flex flex-col gap-4 sm:flex-row sm:justify-center">
            <Link href="/dashboard">
              <Button size="lg" className="px-8">
                立即开始
              </Button>
            </Link>
            <Button variant="outline" size="lg" className="px-8">
              了解更多
            </Button>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="container py-20">
        <div className="mx-auto grid gap-8 md:grid-cols-2 lg:grid-cols-4">
          <Card className="relative overflow-hidden">
            <CardHeader className="pb-4">
              <Brain className="h-8 w-8 text-primary" />
              <CardTitle>智能理解</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                利用先进的AI模型，深度理解您的知识和需求，提供个性化建议。
              </CardDescription>
            </CardContent>
          </Card>
          
          <Card className="relative overflow-hidden">
            <CardHeader className="pb-4">
              <Lightbulb className="h-8 w-8 text-primary" />
              <CardTitle>知识管理</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                高效组织和管理您的知识库，快速检索和关联相关信息。
              </CardDescription>
            </CardContent>
          </Card>
          
          <Card className="relative overflow-hidden">
            <CardHeader className="pb-4">
              <Target className="h-8 w-8 text-primary" />
              <CardTitle>智能提醒</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                基于上下文的智能提醒系统，确保您不错过任何重要事项。
              </CardDescription>
            </CardContent>
          </Card>
          
          <Card className="relative overflow-hidden">
            <CardHeader className="pb-4">
              <Zap className="h-8 w-8 text-primary" />
              <CardTitle>高效协作</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                支持团队协作，共享知识库，提高整体工作效率。
              </CardDescription>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* CTA Section */}
      <section className="container py-20 text-center">
        <div className="mx-auto max-w-[980px] space-y-6">
          <h2 className="text-3xl font-bold tracking-tight sm:text-4xl md:text-5xl">
            准备好提升您的工作效率了吗？
          </h2>
          <p className="mx-auto max-w-[700px] text-lg text-muted-foreground sm:text-xl">
            立即开始使用ReMind，体验AI驱动的智能知识管理和提醒系统。
          </p>
          <Link href="/dashboard">
            <Button size="lg" className="px-8">
              免费试用
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t py-12">
        <div className="container flex flex-col items-center justify-between gap-4 md:flex-row">
          <div className="flex items-center space-x-2">
            <Brain className="h-6 w-6 text-primary" />
            <span className="text-lg font-bold">ReMind</span>
          </div>
          <p className="text-sm text-muted-foreground">
            © 2024 ReMind. 保留所有权利。
          </p>
          <div className="flex items-center space-x-4">
            <Button variant="ghost" size="sm">
              隐私政策
            </Button>
            <Button variant="ghost" size="sm">
              服务条款
            </Button>
          </div>
        </div>
      </footer>
    </div>
  );
}