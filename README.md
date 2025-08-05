# 股票分析自动下单系统

本项目包含前后端，旨在实现股票行情分析与自动下单功能。

## 目录结构

```
tushare_stock_basic_20250702213403.csv    # 股票基础数据
backend/                                  # 后端服务（Python）
  ├── main.py                             # 后端主程序
  ├── requirements.txt                    # Python依赖
  ├── stock_names_cache.json              # 股票名称缓存
frontend/                                 # 前端项目（Vue 3 + Vite）
  ├── index.html
  ├── package.json
  ├── src/
  │   ├── App.vue
  │   ├── main.js
  │   ├── assets/
  │   ├── components/
  │   ├── router/
  │   ├── services/
  │   ├── store/
  │   └── views/
```

## 快速开始

### 后端

1. 进入 `backend` 目录，安装依赖：

   ```sh
   pip install -r requirements.txt
   ```

2. 启动后端服务：

   ```sh
   python main.py
   ```

### 前端

1. 进入 `frontend` 目录，安装依赖：

   ```sh
   npm install
   ```

2. 启动前端开发服务器：

   ```sh
   npm run dev
   ```

3. 访问浏览器显示的本地地址（如 http://localhost:5173）。

## 主要功能

- 股票行情展示与分析
- 持仓盈亏实时刷新
- 自动下单接口（需后端支持）
- 现代化前端界面（Vue 3 + Element Plus）

## 相关技术

- 前端：Vue 3, Vite, Element Plus
- 后端：Python, Flask/FastAPI（请根据实际情况补充）
- 数据源：tushare

## 贡献

欢迎提交 issue 和 PR 改进本项目。

## License
MIT