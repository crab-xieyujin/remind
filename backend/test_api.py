import requests
import json

# API基础URL
BASE_URL = "http://localhost:8000"

def test_login():
    """测试登录API"""
    login_data = {
        "username": "testuser",
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/token", data=login_data)
    
    if response.status_code == 200:
        print("登录成功!")
        token_data = response.json()
        print(f"访问令牌: {token_data['access_token'][:20]}...")
        return token_data['access_token']
    else:
        print(f"登录失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return None

def test_get_user_info(token):
    """测试获取用户信息API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
    
    if response.status_code == 200:
        print("获取用户信息成功!")
        user_data = response.json()
        print(f"用户名: {user_data['username']}")
        print(f"邮箱: {user_data['email']}")
        print(f"全名: {user_data['full_name']}")
    else:
        print(f"获取用户信息失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_create_knowledge(token):
    """测试创建知识条目API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    knowledge_data = {
        "title": "测试知识条目",
        "content": "这是一个测试知识条目的内容。",
        "summary": "测试摘要",
        "tags": ["测试", "API"],
        "source": "测试来源",
        "source_type": "text"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/knowledge/",
        headers=headers,
        json=knowledge_data
    )
    
    if response.status_code == 201:
        print("创建知识条目成功!")
        knowledge = response.json()
        print(f"知识条目ID: {knowledge['id']}")
        print(f"标题: {knowledge['title']}")
        return knowledge['id']
    else:
        print(f"创建知识条目失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return None

def test_get_knowledge_list(token):
    """测试获取知识列表API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/knowledge/", headers=headers)
    
    if response.status_code == 200:
        print("获取知识列表成功!")
        knowledge_list = response.json()
        print(f"知识条目数量: {len(knowledge_list)}")
        for item in knowledge_list:
            print(f"- {item['title']} (ID: {item['id']})")
    else:
        print(f"获取知识列表失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_create_reminder(token):
    """测试创建提醒API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    reminder_data = {
        "title": "测试提醒",
        "description": "这是一个测试提醒的描述。",
        "due_date": "2025-11-11T10:00:00",
        "priority": "medium"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/reminders/",
        headers=headers,
        json=reminder_data
    )
    
    if response.status_code == 201:
        print("创建提醒成功!")
        reminder = response.json()
        print(f"提醒ID: {reminder['id']}")
        print(f"标题: {reminder['title']}")
        return reminder['id']
    else:
        print(f"创建提醒失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return None

if __name__ == "__main__":
    print("开始测试API...")
    
    # 测试登录
    token = test_login()
    if not token:
        exit(1)
    
    print("\n" + "="*50 + "\n")
    
    # 测试获取用户信息
    test_get_user_info(token)
    
    print("\n" + "="*50 + "\n")
    
    # 测试创建知识条目
    knowledge_id = test_create_knowledge(token)
    
    print("\n" + "="*50 + "\n")
    
    # 测试获取知识列表
    test_get_knowledge_list(token)
    
    print("\n" + "="*50 + "\n")
    
    # 测试创建提醒
    reminder_id = test_create_reminder(token)
    
    print("\n" + "="*50 + "\n")
    
    print("API测试完成!")