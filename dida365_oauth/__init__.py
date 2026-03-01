"""
Dida365 OAuth2 客户端
"""

import json
import os
import threading
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, urlparse, parse_qs

import requests


class Dida365OAuthClient:
    """Dida365 OAuth2 客户端"""

    # Dida365 OAuth 端点（需要用户确认具体 URL）
    AUTHORIZE_URL = "https://dida365.com/oauth/authorize"
    TOKEN_URL = "https://dida365.com/oauth/token"
    API_BASE_URL = "https://api.dida365.com"

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str = "http://localhost:8080/callback",
        token_file: str = "dida365_tokens.json",
    ):
        """
        初始化 OAuth 客户端

        Args:
            client_id: 应用 Client ID
            client_secret: 应用 Client Secret
            redirect_uri: 回调地址
            token_file: 保存 token 的文件路径
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.token_file = token_file

        self.access_token = None
        self.refresh_token = None
        self._load_tokens()

    def _load_tokens(self):
        """从文件加载 tokens"""
        if os.path.exists(self.token_file):
            with open(self.token_file, "r") as f:
                data = json.load(f)
                self.access_token = data.get("access_token")
                self.refresh_token = data.get("refresh_token")

    def _save_tokens(self, access_token: str, refresh_token: str):
        """保存 tokens 到文件"""
        self.access_token = access_token
        self.refresh_token = refresh_token
        with open(self.token_file, "w") as f:
            json.dump(
                {"access_token": access_token, "refresh_token": refresh_token},
                f,
                indent=2,
            )

    def get_authorization_url(self, state: str = None, scope: str = "tasks:write tasks:read") -> str:
        """
        生成授权 URL

        Args:
            state: 状态参数，用于防止 CSRF 攻击
            scope: 权限范围

        Returns:
            授权 URL
        """
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": scope,
        }
        if state:
            params["state"] = state

        return f"{self.AUTHORIZE_URL}?{urlencode(params)}"

    def start_authorization(self, state: str = None, open_browser: bool = True) -> str:
        """
        启动授权流程

        Args:
            state: 状态参数
            open_browser: 是否自动打开浏览器

        Returns:
            授权 URL
        """
        auth_url = self.get_authorization_url(state)
        if open_browser:
            print(f"正在打开浏览器: {auth_url}")
            webbrowser.open(auth_url)
        else:
            print(f"请在浏览器中打开以下地址完成授权:")
            print(auth_url)
        return auth_url

    def exchange_code_for_token(self, code: str, scope: str = "tasks:write tasks:read") -> dict:
        """
        用授权码换取 Access Token

        Args:
            code: 授权码
            scope: 权限范围

        Returns:
            包含 token 信息的字典
        """
        import base64

        # 使用 Basic Auth 认证
        auth_string = f"{self.client_id}:{self.client_secret}"
        auth_bytes = auth_string.encode("ascii")
        base64_bytes = base64.b64encode(auth_bytes)
        base64_auth = base64_bytes.decode("ascii")

        headers = {
            "Authorization": f"Basic {base64_auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        }

        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri,
            "scope": scope,
        }

        response = requests.post(self.TOKEN_URL, data=data, headers=headers)
        response.raise_for_status()

        token_data = response.json()
        self._save_tokens(
            token_data["access_token"], token_data.get("refresh_token", "")
        )
        return token_data

    def refresh_access_token(self, scope: str = "tasks:write tasks:read") -> dict:
        """
        刷新 Access Token

        Args:
            scope: 权限范围

        Returns:
            新的 token 信息
        """
        import base64

        if not self.refresh_token:
            raise ValueError("No refresh token available")

        # 使用 Basic Auth 认证
        auth_string = f"{self.client_id}:{self.client_secret}"
        auth_bytes = auth_string.encode("ascii")
        base64_bytes = base64.b64encode(auth_bytes)
        base64_auth = base64_bytes.decode("ascii")

        headers = {
            "Authorization": f"Basic {base64_auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        }

        data = {
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
            "scope": scope,
        }

        response = requests.post(self.TOKEN_URL, data=data, headers=headers)
        response.raise_for_status()

        token_data = response.json()
        self._save_tokens(
            token_data["access_token"], token_data.get("refresh_token", self.refresh_token)
        )
        return token_data

    def wait_for_callback(self, timeout: int = 300) -> str:
        """
        启动本地服务器等待授权回调

        Args:
            timeout: 超时时间（秒）

        Returns:
            授权码

        """
        import time

        authorization_code = None
        server = None
        callback_received = threading.Event()

        class CallbackHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                nonlocal authorization_code
                query = urlparse(self.path).query
                params = parse_qs(query)

                if "code" in params:
                    authorization_code = params["code"][0]
                    callback_received.set()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(
                        "<html><body><h1>Authorization successful! Please close this window.</h1></body></html>".encode(
                            "utf-8"
                        )
                    )
                else:
                    callback_received.set()
                    self.send_response(400)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(
                        "<html><body><h1>Authorization failed, please retry.</h1></body></html>".encode(
                            "utf-8"
                        )
                    )

            def log_message(self, format, *args):
                pass

        # 解析回调地址获取端口
        parsed = urlparse(self.redirect_uri)
        port = parsed.port or 8080

        server = HTTPServer(("localhost", port), CallbackHandler)

        def run_server():
            server.serve_forever()

        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()

        print(f"等待授权回调... (超时: {timeout}秒)")
        print(f"请在浏览器中完成授权，授权码将自动获取")

        # 等待回调或超时
        if not callback_received.wait(timeout=timeout):
            server.shutdown()
            raise TimeoutError("授权超时，请重试")

        server.shutdown()
        return authorization_code

    def authorize(self, open_browser: bool = True) -> dict:
        """
        完整的授权流程

        Args:
            open_browser: 是否自动打开浏览器

        Returns:
            token 信息
        """
        self.start_authorization(open_browser=open_browser)
        code = self.wait_for_callback()
        return self.exchange_code_for_token(code)

    def get(self, path: str, **kwargs) -> requests.Response:
        """
        发起 GET 请求

        Args:
            path: API 路径
            **kwargs: 其他请求参数

        Returns:
            响应对象
        """
        url = f"{self.API_BASE_URL}{path}"
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {self.access_token}"
        return requests.get(url, headers=headers, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        """
        发起 POST 请求

        Args:
            path: API 路径
            **kwargs: 其他请求参数

        Returns:
            响应对象
        """
        url = f"{self.API_BASE_URL}{path}"
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {self.access_token}"
        return requests.post(url, headers=headers, **kwargs)

    def is_authenticated(self) -> bool:
        """检查是否已认证"""
        return self.access_token is not None

    def get_tokens(self) -> dict:
        """获取当前的 tokens"""
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
        }
