"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { authService } from "@/lib/auth";

export default function AuthSuccessPage() {
  const router = useRouter();
  const { setUser } = useAuth();

  useEffect(() => {
    const handleAuthSuccess = async () => {
      // 从URL参数获取认证信息
      const urlParams = new URLSearchParams(window.location.search);
      const success = urlParams.get("success");
      
      if (success === "true") {
        try {
          // 保存令牌
          const accessToken = urlParams.get("access_token");
          if (accessToken) {
            authService.saveToken(accessToken);
            
            // 获取用户信息
            const userInfo = await authService.getCurrentUser();
            setUser(userInfo);
            
            // 重定向到仪表板
            router.push("/dashboard");
          }
        } catch (error) {
          console.error("处理认证成功时出错:", error);
          // 如果出错，重定向到登录页面
          router.push("/auth");
        }
      } else {
        // 如果没有成功标志，重定向到登录页面
        router.push("/auth");
      }
    };

    handleAuthSuccess();
  }, [router, setUser]);

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
        <p className="mt-4 text-gray-600">正在完成登录...</p>
      </div>
    </div>
  );
}