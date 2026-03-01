#!/usr/bin/env python3
"""
Dida365 OAuth 客户端命令行工具
"""

import argparse
import json
import sys

from dida365_oauth import Dida365OAuthClient


def main():
    parser = argparse.ArgumentParser(description="Dida365 OAuth 客户端")
    parser.add_argument("--client-id", required=True, help="应用 Client ID")
    parser.add_argument("--client-secret", required=True, help="应用 Client Secret")
    parser.add_argument(
        "--redirect-uri",
        default="http://localhost:8080/callback",
        help="回调地址 (默认: http://localhost:8080/callback)",
    )
    parser.add_argument(
        "--token-file",
        default="dida365_tokens.json",
        help="Token 保存文件 (默认: dida365_tokens.json)",
    )
    parser.add_argument(
        "--authorize", action="store_true", help="启动授权流程"
    )
    parser.add_argument(
        "--refresh", action="store_true", help="刷新 Access Token"
    )
    parser.add_argument(
        "--get-url", action="store_true", help="只打印授权 URL，不启动服务器"
    )
    parser.add_argument(
        "--check", action="store_true", help="检查当前认证状态"
    )
    parser.add_argument(
        "--tokens", action="store_true", help="显示当前 tokens"
    )

    args = parser.parse_args()

    client = Dida365OAuthClient(
        client_id=args.client_id,
        client_secret=args.client_secret,
        redirect_uri=args.redirect_uri,
        token_file=args.token_file,
    )

    if args.authorize:
        # 完整授权流程
        try:
            tokens = client.authorize(open_browser=True)
            print("\n授权成功！Token 信息:")
            print(json.dumps(tokens, indent=2, ensure_ascii=False))
            print(f"\nTokens 已保存到: {args.token_file}")
        except Exception as e:
            print(f"授权失败: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.get_url:
        # 只打印授权 URL
        url = client.get_authorization_url()
        print(url)

    elif args.refresh:
        # 刷新 token
        try:
            tokens = client.refresh_access_token()
            print("Token 刷新成功！")
            print(json.dumps(tokens, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Token 刷新失败: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.check:
        # 检查认证状态
        if client.is_authenticated():
            print("已认证 ✓")
        else:
            print("未认证 ✗")

    elif args.tokens:
        # 显示 tokens
        tokens = client.get_tokens()
        if tokens["access_token"]:
            print("当前 Tokens:")
            print(json.dumps(tokens, indent=2, ensure_ascii=False))
        else:
            print("未获取到 tokens")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
