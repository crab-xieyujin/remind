import asyncio
from app.core.database import SessionLocal
from app.models.user import User
import bcrypt

def create_test_user():
    # 获取数据库会话
    db = SessionLocal()
    
    try:
        # 检查是否已存在测试用户
        existing_user = db.query(User).filter(User.username == "testuser").first()
        if existing_user:
            print("测试用户已存在")
            return
        
        # 手动创建哈希密码
        password = "testpass123"
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # 创建测试用户
        test_user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=hashed_password,
            full_name="测试用户",
            is_active=True,
            is_superuser=False
        )
        
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        
        print(f"成功创建测试用户: {test_user.username} (ID: {test_user.id})")
    except Exception as e:
        print(f"创建测试用户失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_user()