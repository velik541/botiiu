from fastapi import Request

AUTH_COOKIE = "smartdesk_admin"


def is_logged_in(request: Request) -> bool:
    return request.cookies.get(AUTH_COOKIE) == "logged-in"
