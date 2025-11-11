import requests
import json
from datetime import datetime, timedelta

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
        print("✅ 登录成功!")
        token_data = response.json()
        print(f"访问令牌: {token_data['access_token'][:20]}...")
        return token_data['access_token']
    else:
        print(f"❌ 登录失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return None

def test_get_user_info(token):
    """测试获取用户信息API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
    
    if response.status_code == 200:
        print("✅ 获取用户信息成功!")
        user_data = response.json()
        print(f"用户名: {user_data['username']}")
        print(f"邮箱: {user_data['email']}")
        print(f"全名: {user_data['full_name']}")
    else:
        print(f"❌ 获取用户信息失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_create_knowledge(token):
    """测试创建知识条目API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    knowledge_data = {
        "title": "测试知识条目",
        "content": "这是一个测试知识条目的内容。包含了一些重要的信息。",
        "summary": "测试摘要",
        "tags": ["测试", "API", "知识管理"],
        "source": "测试来源",
        "source_type": "text"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/knowledge/",
        headers=headers,
        json=knowledge_data
    )
    
    if response.status_code == 201:
        print("✅ 创建知识条目成功!")
        knowledge = response.json()
        print(f"知识条目ID: {knowledge['id']}")
        print(f"标题: {knowledge['title']}")
        print(f"标签: {knowledge['tags']}")
        return knowledge['id']
    else:
        print(f"❌ 创建知识条目失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return None

def test_get_knowledge_list(token):
    """测试获取知识列表API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/knowledge/", headers=headers)
    
    if response.status_code == 200:
        print("✅ 获取知识列表成功!")
        knowledge_list = response.json()
        print(f"知识条目数量: {len(knowledge_list)}")
        for item in knowledge_list:
            print(f"- {item['title']} (ID: {item['id']})")
    else:
        print(f"❌ 获取知识列表失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_get_knowledge_detail(token, knowledge_id):
    """测试获取知识详情API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/knowledge/{knowledge_id}", headers=headers)
    
    if response.status_code == 200:
        print("✅ 获取知识详情成功!")
        knowledge = response.json()
        print(f"标题: {knowledge['title']}")
        print(f"内容: {knowledge['content'][:50]}...")
        print(f"标签: {knowledge['tags']}")
    else:
        print(f"❌ 获取知识详情失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_search_knowledge(token):
    """测试搜索知识API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    search_data = {"query": "测试"}
    
    response = requests.post(
        f"{BASE_URL}/api/v1/knowledge/search",
        headers=headers,
        json=search_data
    )
    
    if response.status_code == 200:
        print("✅ 搜索知识成功!")
        results = response.json()
        print(f"搜索结果数量: {len(results)}")
        for item in results:
            print(f"- {item['title']} (ID: {item['id']})")
    else:
        print(f"❌ 搜索知识失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_create_reminder(token, knowledge_id=None):
    """测试创建提醒API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # 设置提醒时间为明天
    tomorrow = datetime.now() + timedelta(days=1)
    tomorrow_str = tomorrow.isoformat()
    
    reminder_data = {
        "title": "测试提醒",
        "description": "这是一个测试提醒的描述。",
        "due_date": tomorrow_str,
        "priority": "medium"
    }
    
    # 如果提供了知识ID，关联到知识
    if knowledge_id:
        reminder_data["knowledge_id"] = knowledge_id
    
    response = requests.post(
        f"{BASE_URL}/api/v1/reminders/",
        headers=headers,
        json=reminder_data
    )
    
    if response.status_code == 201:
        print("✅ 创建提醒成功!")
        reminder = response.json()
        print(f"提醒ID: {reminder['id']}")
        print(f"标题: {reminder['title']}")
        print(f"到期时间: {reminder['due_date']}")
        return reminder['id']
    else:
        print(f"❌ 创建提醒失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return None

def test_get_reminders(token):
    """测试获取提醒列表API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/reminders/", headers=headers)
    
    if response.status_code == 200:
        print("✅ 获取提醒列表成功!")
        reminders = response.json()
        print(f"提醒数量: {len(reminders)}")
        for item in reminders:
            status = "已完成" if item['is_completed'] else "未完成"
            print(f"- {item['title']} (ID: {item['id']}, 状态: {status})")
    else:
        print(f"❌ 获取提醒列表失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_update_reminder(token, reminder_id):
    """测试更新提醒API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # 设置提醒时间为后天
    day_after_tomorrow = datetime.now() + timedelta(days=2)
    day_after_tomorrow_str = day_after_tomorrow.isoformat()
    
    update_data = {
        "due_date": day_after_tomorrow_str,
        "priority": "high"
    }
    
    response = requests.put(
        f"{BASE_URL}/api/v1/reminders/{reminder_id}",
        headers=headers,
        json=update_data
    )
    
    if response.status_code == 200:
        print("✅ 更新提醒成功!")
        reminder = response.json()
        print(f"更新后的提醒: {reminder['title']}")
        print(f"新的到期时间: {reminder['due_date']}")
        print(f"新的优先级: {reminder['priority']}")
    else:
        print(f"❌ 更新提醒失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_complete_reminder(token, reminder_id):
    """测试完成提醒API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.post(
        f"{BASE_URL}/api/v1/reminders/{reminder_id}/complete",
        headers=headers
    )
    
    if response.status_code == 200:
        print("✅ 完成提醒成功!")
        reminder = response.json()
        print(f"已完成的提醒: {reminder['title']}")
    else:
        print(f"❌ 完成提醒失败: {response.status_code}")
        print(f"错误信息: {response.text}")

def test_delete_reminder(token, reminder_id):
    """测试删除提醒API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.delete(
        f"{BASE_URL}/api/v1/reminders/{reminder_id}",
        headers=headers
    )
    
    if response.status_code == 204:
        print("✅ 删除提醒成功!")
    else:
        print(f"❌ 删除提醒失败: {response.status_code}")
        print(f"错误信息: {response.text}")

if __name__ == "__main__":
    print("🚀 开始全面测试API...")
    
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
    
    # 测试获取知识详情
    if knowledge_id:
        test_get_knowledge_detail(token, knowledge_id)
    
    print("\n" + "="*50 + "\n")
    
    # 测试搜索知识
    test_search_knowledge(token)
    
    print("\n" + "="*50 + "\n")
    
    # 测试创建提醒
    reminder_id = test_create_reminder(token, knowledge_id)
    
    print("\n" + "="*50 + "\n")
    
    # 测试获取提醒列表
    test_get_reminders(token)
    
    print("\n" + "="*50 + "\n")
    
    # 测试更新提醒
    if reminder_id:
        test_update_reminder(token, reminder_id)
    
    print("\n" + "="*50 + "\n")
    
    # 测试完成提醒
    if reminder_id:
        test_complete_reminder(token, reminder_id)
    
    print("\n" + "="*50 + "\n")
    
    # 测试删除提醒
    if reminder_id:
        test_delete_reminder(token, reminder_id)
    
    print("\n" + "="*50 + "\n")
    
    print("🎉 全面API测试完成!")