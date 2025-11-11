'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { useAuth } from '@/contexts/AuthContext';

export default function OAuthTestPage() {
  const [authUrl, setAuthUrl] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { getOAuthAuthorizationUrl } = useAuth();

  const handleGetAuthUrl = async (provider: string) => {
    setIsLoading(true);
    setError('');
    setAuthUrl('');
    
    try {
      const url = await getOAuthAuthorizationUrl(provider);
      setAuthUrl(url);
    } catch (err: any) {
      setError(err.message || '获取授权URL失败');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background py-12 px-4 sm:px-6 lg:px-8">
      <div className="w-full max-w-2xl">
        <Card>
          <CardHeader>
            <CardTitle>OAuth2 测试页面</CardTitle>
            <CardDescription>
              测试Google和GitHub OAuth2登录功能
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid grid-cols-2 gap-4">
              <Button 
                onClick={() => handleGetAuthUrl('google')}
                disabled={isLoading}
                variant="outline"
              >
                获取Google授权URL
              </Button>
              <Button 
                onClick={() => handleGetAuthUrl('github')}
                disabled={isLoading}
                variant="outline"
              >
                获取GitHub授权URL
              </Button>
            </div>
            
            {authUrl && (
              <div className="space-y-2">
                <Label htmlFor="authUrl">授权URL:</Label>
                <Input 
                  id="authUrl"
                  value={authUrl} 
                  readOnly 
                  className="font-mono text-xs"
                />
                <Button 
                  onClick={() => window.open(authUrl, '_blank')}
                  className="w-full"
                >
                  在新窗口中打开授权页面
                </Button>
              </div>
            )}
            
            {error && (
              <Alert variant="destructive">
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
            
            <div className="bg-muted p-4 rounded-md">
              <h3 className="font-medium mb-2">说明:</h3>
              <ol className="list-decimal list-inside space-y-1 text-sm text-muted-foreground">
                <li>点击上方按钮获取OAuth2授权URL</li>
                <li>复制URL并在浏览器中打开，或点击"在新窗口中打开授权页面"</li>
                <li>在OAuth提供商网站上完成授权</li>
                <li>授权后，您将被重定向回应用的回调页面</li>
                <li>如果配置正确，您将自动登录并跳转到仪表板</li>
              </ol>
            </div>
            
            <div className="bg-muted p-4 rounded-md">
              <h3 className="font-medium mb-2">配置要求:</h3>
              <ul className="list-disc list-inside space-y-1 text-sm text-muted-foreground">
                <li>确保已在backend/.env中配置了正确的OAuth2客户端ID和密钥</li>
                <li>确保OAuth2应用的重定向URI与.env中的配置一致</li>
                <li>对于Google OAuth2，确保您的账号已添加为测试用户</li>
              </ul>
            </div>
            
            <div className="text-center">
              <Button 
                variant="outline" 
                onClick={() => window.location.href = '/auth'}
              >
                返回登录页面
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}