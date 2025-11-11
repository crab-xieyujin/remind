'use client';

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2 } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import Link from 'next/link';

export default function OAuthCallbackPage() {
  const [error, setError] = useState('');
  const [isProcessing, setIsProcessing] = useState(true);
  const router = useRouter();
  const searchParams = useSearchParams();
  const { handleOAuthCallback } = useAuth();

  useEffect(() => {
    const processOAuthCallback = async () => {
      const provider = searchParams.get('provider');
      const code = searchParams.get('code');
      const state = searchParams.get('state');
      const error = searchParams.get('error');

      // 如果有错误，显示错误信息
      if (error) {
        setError(`OAuth认证失败: ${decodeURIComponent(error)}`);
        setIsProcessing(false);
        return;
      }

      // 错误情况下，只要求provider参数存在
      if (!provider) {
        setError('OAuth回调参数不完整 - 缺少提供商信息');
        setIsProcessing(false);
        return;
      }

      try {
        // 处理OAuth回调
        await handleOAuthCallback(provider, code, state);
        
        // 登录成功，重定向到仪表板
        router.push('/dashboard');
      } catch (err: any) {
        setError(err.message || 'OAuth登录失败，请稍后再试');
        setIsProcessing(false);
      }
    };

    processOAuthCallback();
  }, [searchParams, router, handleOAuthCallback]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-background py-12 px-4 sm:px-6 lg:px-8">
      <div className="w-full max-w-md">
        <Card>
          <CardHeader>
            <CardTitle>正在处理登录</CardTitle>
            <CardDescription>
              请稍候，我们正在验证您的身份...
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {isProcessing && (
              <div className="flex justify-center py-4">
                <Loader2 className="h-8 w-8 animate-spin text-primary" />
              </div>
            )}
            
            {error && (
              <Alert variant="destructive">
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
            
            {!isProcessing && !error && (
              <Alert>
                <AlertDescription>
                  登录成功！正在跳转到仪表板...
                </AlertDescription>
              </Alert>
            )}
            
            {error && (
              <div className="mt-4 text-center">
                <Link
                  href="/auth"
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary"
                >
                  返回登录
                </Link>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}