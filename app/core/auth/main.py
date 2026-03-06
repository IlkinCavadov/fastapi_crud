import logging

from service import register_user, login, logout, refresh_access_token, get_current_user
from exceptions import AuthenticationError

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
    print("=== Auth Demo ===")

    # 1. Register
    user = register_user("eva", "SecurePassword!")
    print(f"Registered:  {user.username} id={user.id}")
    print(f"Hash preview: {user.password_hash[:60]}...\n")

    # 2. Login

    tokens = login("eva", "SecurePassword!")
    print(f" Access token: {tokens.access_token[:60]}...\n")
    print(f"Expires at:  {tokens.access_expires_at}")
    print(f"Refresh token:  {tokens.refresh_token[:40]}...\n")

    # 3. Verify access token

    uid = get_current_user(tokens.access_token)
    print(f"Token valid - user_id: {uid}\n")

    # 4. Refresh

    new_tokens = refresh_access_token(tokens.refresh_token)
    print(f" Rotated token: {new_tokens.access_token[:60]}...\n")

    # 5. Wrong Password

    try:
        login("eva", "wrongpassword")
    except AuthenticationError as e:
        print(f"Bad password (expected): {e}\n")

    # 6. Rate Limit

    for _ in range(5):
        try:
            login("eva", "wrong")
        except AuthenticationError:
            pass
    try:
        login("eva", "SecurePassword!")

    except AuthenticationError as e:
        print(f"Rate limited (expected): {e}\n")

    # 7. Logout

    logout(new_tokens.refresh_token)
    try:
        refresh_access_token(new_tokens.refresh_token)
    except AuthenticationError as e:
        print(f"Logout confirmed (expected): {e}")
