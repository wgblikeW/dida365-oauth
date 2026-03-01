# Dida365 OAuth 客户端

Dida365 OAuth2 客户端命令行工具，用于完成 Dida365 账号的 OAuth 授权流程，然后获取 Access Token 凭据供其它工具调用 Dida365 提供的相关 API 服务。

## 安装

```bash
pip install -e .
```

或使用 uv：

```bash
uv pip install -e .
```

## 使用方法

### 1. 基本授权流程

首先需要在 [Dida365 开放平台](https://dida365.com) 注册应用，获取 `Client ID` 和 `Client Secret`。

```bash
dida365-oauth --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET --authorize
```

执行上述命令后：
1. 脚本会自动打开浏览器访问 Dida365 授权页面
2. 在浏览器中完成登录和授权
3. 授权成功后，Access Token 和 Refresh Token 会自动保存到本地文件

### 2. 获取授权 URL（不启动服务器）

如果你只想获取授权 URL 自行处理，可以使用：

```bash
dida365-oauth --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET --get-url
```

### 3. 刷新 Access Token

Access Token 过期后，可以使用 Refresh Token 刷新：

```bash
dida365-oauth --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET --refresh
```

### 4. 检查认证状态

```bash
dida365-oauth --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET --check
```

### 5. 查看当前 Tokens

```bash
dida365-oauth --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET --tokens
```

## 常用 Flags

| Flag | 描述 | 默认值 |
|------|------|--------|
| `--client-id` | 应用 Client ID | (必需) |
| `--client-secret` 应用 Client Secret | (必需) |
| `--redirect-uri` | OAuth 回调地址 | `http://localhost:8080/callback` |
| `--token-file` | Token 保存文件路径 | `dida365_tokens.json` |
| `--authorize` | 启动完整授权流程 | - |
| `--get-url` | 仅打印授权 URL | - |
| `--refresh` | 刷新 Access Token | - |
| `--check` | 检查认证状态 | - |
| `--tokens` | 显示当前 tokens | - |

## 注意事项

- 默认回调地址为 `http://localhost:8080/callback`，确保该端口可用
- 首次授权成功后，tokens 会保存在 `dida365_tokens.json` 文件中
- 请妥善保管你的 `Client Secret`，不要泄露给他人
