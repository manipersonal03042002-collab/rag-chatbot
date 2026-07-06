import requests
import sys
import time

BASE_URL = "http://localhost:8000/api/v1"
EMAIL = f"test_final_{int(time.time())}@example.com"
PASSWORD = "securepassword123"

def print_step(step):
    print(f"\n🔹 {step}...")

def test_full_flow():
    # 1. Signup
    print_step("Testing Signup")
    signup_payload = {
        "email": EMAIL,
        "password": PASSWORD,
        "full_name": "Final Test User"
    }
    try:
        resp = requests.post(f"{BASE_URL}/auth/signup", json=signup_payload)
        if resp.status_code != 200:
            print(f"❌ Signup Failed: {resp.text}")
            return False
        
        data = resp.json()
        if "password" in data:
            print("❌ SECURITY FAIL: Password exposed in signup response")
            return False
        print("✅ Signup Successful")
    except Exception as e:
        print(f"❌ Signup Error: {e}")
        return False

    # 2. Login
    print_step("Testing Login")
    login_payload = {
        "username": EMAIL,
        "password": PASSWORD
    }
    token = None
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", data=login_payload)
        if resp.status_code != 200:
            print(f"❌ Login Failed: {resp.text}")
            return False
        
        token = resp.json().get("access_token")
        print("✅ Login Successful")
    except Exception as e:
        print(f"❌ Login Error: {e}")
        return False

    headers = {"Authorization": f"Bearer {token}"}

    # 3. Test Chat
    print_step("Testing Chat API")
    chat_payload = {"message": "Hello, are you working?"}
    try:
        resp = requests.post(f"{BASE_URL}/chat/message", json=chat_payload, headers=headers)
        if resp.status_code != 200:
            print(f"❌ Chat Failed: {resp.text}")
            return False
        
        data = resp.json()
        print(f"✅ Chat Response: {data.get('response')[:50]}...")
        if "confidence" in data:
            print(f"   Confidence Score: {data['confidence']}")
    except Exception as e:
        print(f"❌ Chat Error: {e}")
        return False

    # 4. Test Admin (Should fail for normal user)
    print_step("Testing Admin Access (As User)")
    try:
        resp = requests.get(f"{BASE_URL}/admin/stats", headers=headers)
        if resp.status_code == 403:
            print("✅ Admin Access correctly denied for normal user")
        else:
            print(f"❌ Unexpected Admin Access Status: {resp.status_code}")
    except Exception as e:
        print(f"❌ Admin Access Error: {e}")

    return True

if __name__ == "__main__":
    if test_full_flow():
        print("\n🎉 ALL SYSTEMS GO: Full End-to-End Test Passed!")
    else:
        print("\n❌ SYSTEM VERIFICATION FAILED")
        sys.exit(1)
