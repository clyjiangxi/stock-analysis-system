import tushare as ts
import fastapi
from fastapi.middleware.cors import CORSMiddleware
import json
import os
import asyncio
from datetime import datetime, timedelta
import pandas as pd
import time
import requests

# 在这里替换成您的Tushare Token
TUSHARE_TOKEN = '44c7245f4f0f2efc208de91ed949f8e914577ef52a51aba844f8b6a9'
ts.set_token(TUSHARE_TOKEN)
pro = ts.pro_api()

app = fastapi.FastAPI()

# 存储股票代码和名称的映射
stock_name_map = {}
STOCK_NAMES_CACHE_FILE = os.path.join(os.path.dirname(__file__), 'stock_names_cache.json')

# 新增全局缓存字典
history_cache = {}
stocks_cache = {}

# 常见指数映射
INDEX_NAME_MAP = {
    '000001.SH': '上证指数',
    '399001.SZ': '深证成指',
    '399006.SZ': '创业板指',
    '399005.SZ': '中小板指',
    '000300.SH': '沪深300',
    '000016.SH': '上证50',
    '000688.SH': '科创50',
    '000852.SH': '中证1000',
    # 可根据需要继续补充
}

def load_stock_names():
    global stock_name_map
    # 尝试从缓存文件加载
    if os.path.exists(STOCK_NAMES_CACHE_FILE):
        try:
            with open(STOCK_NAMES_CACHE_FILE, 'r', encoding='utf-8') as f:
                stock_name_map = json.load(f)
            print(f"已从缓存加载 {len(stock_name_map)} 条股票名称信息。")
            print("部分内容：", dict(list(stock_name_map.items())[:10]))
            print("缓存文件路径：", STOCK_NAMES_CACHE_FILE)
            return True, None
        except Exception as e:
            print(f"加载股票名称缓存失败: {e}，将尝试从Tushare获取。")

    # 如果缓存不存在或加载失败，则从Tushare获取
    try:
        print("正在从Tushare加载股票基本信息...")
        df = pro.stock_basic(exchange='', list_status='L', fields='ts_code,name')
        stock_name_map = df.set_index('ts_code')['name'].to_dict()
        # 保存到缓存文件
        with open(STOCK_NAMES_CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(stock_name_map, f, ensure_ascii=False, indent=4)
        print(f"已从Tushare加载并缓存 {len(stock_name_map)} 条股票名称信息。")
        print("部分内容：", dict(list(stock_name_map.items())[:10]))
        print("缓存文件写入路径：", STOCK_NAMES_CACHE_FILE)
        return True, None
    except Exception as e:
        err_msg = str(e)
        print(f"从Tushare加载股票名称信息失败: {err_msg}")
        stock_name_map = {} # 加载失败时设置为空字典，避免后续报错
        if '每小时最多访问该接口1次' in err_msg:
            print("Tushare接口限流：每小时只能刷新一次股票名称缓存。请耐心等待1小时后再试。")
            return False, "Tushare接口限流：每小时只能刷新一次股票名称缓存。请耐心等待1小时后再试。"
        print("股票名称信息加载失败，将无法显示股票名称。请稍后再试或检查Tushare权限。")
        return False, f"股票名称信息加载失败：{err_msg}"

# 周期性刷新股票名称
async def refresh_stock_names_periodically():
    while True:
        await asyncio.sleep(3600) # 每小时刷新一次 (3600秒)
        print("--- 正在定时刷新股票名称缓存 --- ")
        load_stock_names()

# 在应用启动时加载股票名称并启动定时任务
@app.on_event("startup")
async def startup_event():
    load_stock_names()
    asyncio.create_task(refresh_stock_names_periodically())

# 设置CORS中间件，允许前端跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，在生产环境中应更严格
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

def get_stock_info_from_eastmoney(secid):
    url = f"http://push2delay.eastmoney.com/api/qt/stock/get?secid={secid}"
    try:
        resp = requests.get(url, timeout=5)
        data = resp.json().get("data", {})
        name = data.get("f58", "未知")
        price = data.get("f43", 0)
        price = price / 100 if price else None
        # f3为涨跌幅，单位为百分比*100
        change = data.get("f3", None)
        if change is not None:
            change = change / 100
        else:
            last_close = data.get("f60", 0)
            if last_close:
                change = (price * 100 - last_close) / last_close
            else:
                change = 0
        return {
            "secid": secid,
            "name": name,
            "price": price,
            "change": change
        }
    except Exception as e:
        # print(f"东方财富API获取失败: {e}")
        return None

def tushare_to_eastmoney_secid(ts_code):
    code, market = ts_code.split('.')
    if market == 'SH':
        return f"1.{code}"
    elif market == 'SZ':
        return f"0.{code}"
    else:
        return None

@app.get("/api/stocks")
def get_stocks(codes: str):
    """
    获取一个或多个股票/指数的最新行情数据，全部通过东方财富API获取。
    codes参数应为逗号分隔的Tushare股票代码，例如: 600519.SH,000001.SH,399001.SZ
    """
    print(f"收到获取股票行情请求，代码: {codes}")
    if not codes:
        return fastapi.responses.JSONResponse(
            status_code=400, 
            content={"error": "股票代码不能为空"}
        )
    result_data = []
    for ts_code in codes.split(','):
        secid = tushare_to_eastmoney_secid(ts_code)
        if not secid:
            continue
        em_data = get_stock_info_from_eastmoney(secid)
        if em_data:
            # 优先用指数映射表
            name = INDEX_NAME_MAP.get(ts_code, em_data.get('name', '未知'))
            stock_info = {
                "ts_code": ts_code,
                "name": name,
                "price": em_data.get("price"),
                "change": em_data.get("change")
            }
            result_data.append(stock_info)
    if not result_data:
        print("所有股票数据均未获取到，返回404")
        return fastapi.responses.JSONResponse(
            status_code=404, 
            content={"error": "未找到相关股票代码的数据"}
        )
    print(f"成功返回 {len(result_data)} 条股票数据")
    return result_data

# 获取全部历史日线数据
def get_all_daily(ts_code):
    all_data = []
    offset = 0
    limit = 6000
    while True:
        df = pro.daily(ts_code=ts_code, offset=offset, limit=limit)
        if df.empty:
            break
        all_data.append(df)
        if len(df) < limit:
            break
        offset += limit
    if all_data:
        return pd.concat(all_data, ignore_index=True)
    else:
        return pd.DataFrame()

# 最佳买卖点分析
def best_buy_sell_points(df):
    min_price = float('inf')
    max_profit = 0
    buy_date = sell_date = None
    min_date = None
    for i in range(len(df)):
        price = df.iloc[i]['close']
        date = df.iloc[i]['trade_date']
        if price < min_price:
            min_price = price
            min_date = date
        profit = price - min_price
        if profit > max_profit:
            max_profit = profit
            buy_date = min_date
            sell_date = date
    return {
        "best_buy_date": buy_date,
        "best_sell_date": sell_date,
        "max_profit": max_profit
    }

def get_advice(df):
    close = df['close']
    vol = df['vol']
    ma5 = close.rolling(5).mean().iloc[0]
    ma10 = close.rolling(10).mean().iloc[0]
    ma20 = close.rolling(20).mean().iloc[0]
    ma60 = close.rolling(60).mean().iloc[0] if len(close) >= 60 else None
    current = close.iloc[0]
    min_price = close.min()
    max_price = close.max()
    recent_vol = vol.head(5).mean()
    avg_vol = vol.mean()
    pct_chg_5d = (close.iloc[0] - close.iloc[4]) / close.iloc[4] * 100 if len(close) >= 5 else 0
    # 均线多头排列且当前价在均线之上
    if current > ma5 > ma10 > ma20 and current > ma20:
        if recent_vol > avg_vol * 1.2:
            return "建议买入（多头排列+放量上涨，趋势强劲）"
        else:
            return "建议买入（多头排列，趋势向上）"
    # 均线空头排列且当前价在均线之下
    if current < ma5 < ma10 < ma20 and current < ma20:
        if recent_vol > avg_vol * 1.2:
            return "建议卖出（空头排列+放量下跌，风险大）"
        else:
            return "建议卖出（空头排列，趋势向下）"
    # 动量追涨
    if pct_chg_5d > 5 and recent_vol > avg_vol * 1.2:
        return "建议短线买入（5日涨幅大+放量）"
    # 动量追跌
    if pct_chg_5d < -5 and recent_vol > avg_vol * 1.2:
        return "建议短线卖出（5日跌幅大+放量）"
    # 超跌反弹
    if current <= min_price * 1.05 and close.head(3).diff().gt(0).sum() >= 2:
        return "建议关注买入（超跌反弹）"
    # 超涨回调
    if current >= max_price * 0.95 and close.head(3).diff().lt(0).sum() >= 2:
        return "建议卖出（超涨回调）"
    return "建议观望（无明显赚钱信号，耐心等待）"

@app.get("/api/stock_history")
def get_stock_history(ts_code: str, days: int = 60):
    """
    获取指定股票的近days天日线数据并进行分析统计。
    """
    if not ts_code:
        return fastapi.responses.JSONResponse(
            status_code=400, 
            content={"error": "股票代码不能为空"}
        )
    try:
        now = time.time()
        cache_ttl = 600  # 缓存10分钟
        cache_key = f"{ts_code}_{days}d"
        # 命中缓存且未过期
        if cache_key in history_cache:
            cache_data, cache_time = history_cache[cache_key]
            if now - cache_time < cache_ttl:
                print(f"命中缓存：{cache_key}")
                return cache_data

        today = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y%m%d')
        full_df = pro.daily(ts_code=ts_code, start_date=start_date, end_date=today)
        if full_df.empty:
            return fastapi.responses.JSONResponse(
                status_code=404, 
                content={"error": "未找到该股票的历史数据"}
            )
        analysis_results = {
            "total_days": len(full_df),
            "avg_close_price": full_df['close'].mean(),
            "max_close_price": full_df['close'].max(),
            "max_close_price_date": full_df.loc[full_df['close'].idxmax(), 'trade_date'],
            "min_close_price": full_df['close'].min(),
            "min_close_price_date": full_df.loc[full_df['close'].idxmin(), 'trade_date'],
            "max_pct_chg": full_df['pct_chg'].max(),
            "min_pct_chg": full_df['pct_chg'].min(),
            "avg_vol": full_df['vol'].mean(),
        }
        best_points = best_buy_sell_points(full_df)
        analysis_results.update(best_points)
        # 更完善的建议算法
        advice = get_advice(full_df)
        analysis_results['advice'] = advice
        result = {
            "history_data": full_df.to_dict(orient='records'),
            "analysis": analysis_results
        }
        # 写入缓存
        history_cache[cache_key] = (result, now)
        print(f"写入缓存：{cache_key}")
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        return fastapi.responses.JSONResponse(
            status_code=500, 
            content={"error": f"获取或分析历史数据时出错: {e}"}
        )

@app.get("/api/refresh_stock_names")
def refresh_stock_names_api():
    """
    手动刷新股票名称缓存。
    """
    try:
        success, msg = load_stock_names()
        if success:
            return {"success": True, "message": "股票名称缓存已刷新。"}
        else:
            return {"success": False, "message": msg or "刷新失败，原因未知。"}
    except Exception as e:
        return {"success": False, "message": f"刷新失败: {e}"}

# 如果您直接运行这个文件，可以使用uvicorn来启动服务
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
