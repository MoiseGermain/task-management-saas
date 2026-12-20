
import os
import sys
import uuid

import requests


BASE_URL = os.environ.get(
    "API_BASE_URL",
    "http://127.0.0.1:5005"
).rstrip("/")

SESSION = requests.Session()
TIMEOUT = 15


def check(condition, message):
    if not condition:
        print(f"FAILED: {message}")
        sys.exit(1)

    print(f"PASSED: {message}")


def main():
    unique_id = uuid.uuid4().hex[:12]
    email = f"smoke-{unique_id}@example.com"
    username = f"smoke-{unique_id}"
    password = f"SmokeTest-{uuid.uuid4().hex[:16]}"

    # 1. Gateway health
    response = SESSION.get(
        f"{BASE_URL}/health",
        timeout=TIMEOUT
    )
    check(response.status_code == 200, "API Gateway health")

    data = response.json()
    check(data.get("status") == "healthy", "Health response")

    # 2. Register a unique test user
    response = SESSION.post(
        f"{BASE_URL}/api/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password
        },
        timeout=TIMEOUT
    )
    check(response.status_code == 201, "User registration")

    # 3. Authenticate
    response = SESSION.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": email,
            "password": password
        },
        timeout=TIMEOUT
    )
    check(response.status_code == 200, "User login")

    token = response.json().get("access_token")
    check(bool(token), "JWT received")

    headers = {"Authorization": f"Bearer {token}"}

    # 4. Create a task
    task_title = f"CI smoke test {unique_id}"

    response = SESSION.post(
        f"{BASE_URL}/api/tasks/",
        json={
            "title": task_title,
            "description": "Automated post-deployment smoke test",
            "status": "pending"
        },
        headers=headers,
        timeout=TIMEOUT
    )
    if response.status_code != 201:
        print(f"Task creation HTTP status: {response.status_code}")
        print(f"Task creation response: {response.text[:1000]}")
        sys.exit(1)

    check(True, "Task creation")
    task = response.json().get("task", {})
    task_id = task.get("id")
    check(task_id is not None, "Task ID returned")

    # 5. Retrieve the task
    response = SESSION.get(
        f"{BASE_URL}/api/tasks/{task_id}",
        headers=headers,
        timeout=TIMEOUT
    )
    check(response.status_code == 200, "Task retrieval")

    retrieved_task = response.json().get("task", {})
    check(
        retrieved_task.get("title") == task_title,
        "Retrieved task matches created task"
    )

    print("All post-deployment smoke tests passed.")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException:
        print("FAILED: API request could not be completed.")
        sys.exit(1)
