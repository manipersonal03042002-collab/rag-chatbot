import requests
import sys

BASE_URL = "http://localhost:8000/api/v1"

def test_signup():
    print("Testing Signup...")
    payload = {
        "email": "test_secure_v2@example.com",
        "password": "securepassword123",
        "full_name": "Secure User V2"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/signup", json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        if response.status_code == 200:
            data = response.json()
            if "password" in data or "hashed_password" in data:
                print("❌ SECURITY FAIL: Password returned in response!")
            else:
                print("✅ Signup Successful & Secure (No password in response)")
            return True
        else:
            print("❌ Signup Failed")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_login():
    print("\nTesting Login...")
    payload = {
        "username": "test_secure_v2@example.com",
        "password": "securepassword123"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/login", data=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("✅ Login Successful")
            return token
        else:
            print("❌ Login Failed")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    if test_signup():
        token = test_login()
        if token:
            print("\n✅ Auth Flow Verified")
        else:
            sys.exit(1)
    else:
        sys.exit(1)
