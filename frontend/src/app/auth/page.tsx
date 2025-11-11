'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, Mail, Github } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';

export default function AuthPage() {
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const router = useRouter();
  const searchParams = useSearchParams();
  const message = searchParams.get('message');
  
  // 使用认证上下文
  const {
    isLoading,
    loginWithPassword,
    getOAuthAuthorizationUrl,
  } = useAuth();
  
  // 表单状态
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  // 处理OAuth回调
  useEffect(() => {
    const provider = searchParams.get('provider');
    const code = searchParams.get('code');
    const state = searchParams.get('state');
    const error = searchParams.get('error');
    
    if (error) {
      setError(`OAuth认证失败: ${error}`);
      return;
    }
    
    if (provider && code && state) {
      // 重定向到OAuth回调处理页面
      router.push(`/auth/callback?provider=${provider}&code=${code}&state=${state}`);
    }
  }, [searchParams, router]);

  // 处理密码登录
  const handlePasswordLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    
    try {
      await loginWithPassword(email, password);
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.message || '登录失败，请稍后再试');
    }
  };

  // 处理OAuth登录
  const handleOAuthLogin = async (provider: string) => {
    setError('');
    setSuccess('');
    
    try {
      const authUrl = await getOAuthAuthorizationUrl(provider);
      window.location.href = authUrl;
    } catch (err: any) {
      setError(err.message || `${provider}登录失败，请稍后再试`);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background py-12 px-4 sm:px-6 lg:px-8">
      <div className="w-full max-w-md">
        <div className="text-center mb-6">
          <div className="mx-auto h-12 w-12 flex items-center justify-center rounded-full bg-primary/10">
            <span className="text-primary font-bold text-xl">R</span>
          </div>
          <h1 className="mt-6 text-3xl font-extrabold text-foreground">
            ReMind
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            您的个人知识管理助手
          </p>
        </div>

        {message && (
          <Alert className="mb-6">
            <AlertDescription>{message}</AlertDescription>
          </Alert>
        )}

        {error && (
          <Alert variant="destructive" className="mb-6">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {success && (
          <Alert className="mb-6">
            <AlertDescription>{success}</AlertDescription>
          </Alert>
        )}

        <Card>
          <CardHeader>
            <CardTitle>登录</CardTitle>
            <CardDescription>使用您的账号登录ReMind</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handlePasswordLogin} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email">账号</Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="您的邮箱"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="password">密码</Label>
                <Input
                  id="password"
                  type="password"
                  placeholder="您的密码"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
              <Button type="submit" className="w-full" disabled={isLoading}>
                {isLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                登录
              </Button>
            </form>
            
            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <Separator className="w-full" />
              </div>
              <div className="relative flex justify-center text-xs uppercase">
                <span className="bg-background px-2 text-muted-foreground">
                  或使用以下方式登录
                </span>
              </div>
            </div>
            
            <div className="grid grid-cols-3 gap-4">
              <Button 
                variant="outline" 
                onClick={() => handleOAuthLogin('google')}
                disabled={isLoading}
              >
                <Mail className="mr-2 h-4 w-4" />
                Google
              </Button>
              <Button 
                variant="outline" 
                onClick={() => handleOAuthLogin('github')}
                disabled={isLoading}
              >
                <Github className="mr-2 h-4 w-4" />
                GitHub
              </Button>
              <Button 
                variant="outline" 
                onClick={() => {
                  // 这里可以添加邮箱验证码登录的逻辑
                  setError('邮箱验证码登录功能正在开发中');
                }}
                disabled={isLoading}
              >
                <Mail className="mr-2 h-4 w-4" />
                邮箱
              </Button>
            </div>
            
            <div className="text-center mt-4">
              <p className="text-sm text-muted-foreground">
                还没有账号？ 
                <Link href="/register" className="underline underline-offset-4 hover:text-primary ml-1">
                  立即注册
                </Link>
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}