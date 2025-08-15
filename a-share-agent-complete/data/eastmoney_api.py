import requests
import json
import time
import pandas as pd
from bs4 import BeautifulSoup
from typing import Dict, List, Optional, Tuple
from config.api_config import EASTMONEY_CONFIG  # 导入配置

class EastMoneyAPI:
    """东方财富网数据接口封装类"""
    
    def __init__(self):
        """初始化请求头，模拟浏览器行为"""
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2",
            "Connection": "keep-alive"
        }
        self.timeout = EASTMONEY_CONFIG.get("timeout", 10)
        self.retry_count = EASTMONEY_CONFIG.get("retry_count", 3)

    def _request_with_retry(self, url: str, params: Optional[Dict] = None) -> Optional[requests.Response]:
        """带重试机制的请求方法"""
        for i in range(self.retry_count):
            try:
                response = requests.get(
                    url, 
                    params=params, 
                    headers=self.headers, 
                    timeout=self.timeout
                )
                if response.status_code == 200:
                    return response
                time.sleep(1)  # 状态码异常时重试前等待
            except Exception as e:
                print(f"请求异常: {e}, 第{i+1}次重试")
                time.sleep(1)
        return None

    def get_index_quote(self, index_code: str) -> Optional[Dict]:
        """
        获取指数实时行情数据
        :param index_code: 指数代码，如"000001"（上证指数）、"399001"（深证成指）
        :return: 包含指数名称、最新价、涨跌幅、成交量等信息的字典
        """
        url = f"http://push2.eastmoney.com/api/qt/stock/get"
        params = {
            "invt": "2",
            "fltt": "2",
            "fields": "f43,f57,f58,f60,f46,f44,f45,f116,f169,f170,f204,f205,f124",
            "secid": f"1.{index_code}" if index_code.startswith(('0', '3')) else f"0.{index_code}"
        }
        
        response = self._request_with_retry(url, params)
        if response:
            data = json.loads(response.text)
            if data.get("data"):
                return {
                    "指数代码": index_code,
                    "指数名称": data["data"]["f57"],
                    "最新价": data["data"]["f43"],
                    "涨跌幅(%)": data["data"]["f44"],
                    "涨跌额": data["data"]["f45"],
                    "开盘价": data["data"]["f46"],
                    "最高价": data["data"]["f47"],
                    "最低价": data["data"]["f48"],
                    "昨收价": data["data"]["f60"],
                    "成交量(手)": data["data"]["f58"],
                    "成交额(万元)": data["data"]["f59"],
                    "更新时间": data["data"]["f124"]
                }
        return None

    def get_stock_quote(self, stock_code: str) -> Optional[Dict]:
        """
        获取个股实时行情数据
        :param stock_code: 股票代码，如"600036"（招商银行）
        :return: 包含股票名称、最新价、涨跌幅等信息的字典
        """
        url = f"http://push2.eastmoney.com/api/qt/stock/get"
        # 沪市代码以6开头，深市以0或3开头
        market_code = "0" if stock_code.startswith('6') else "1"
        params = {
            "invt": "2",
            "fltt": "2",
            "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f22,f116,f183",
            "secid": f"{market_code}.{stock_code}"
        }
        
        response = self._request_with_retry(url, params)
        if response:
            data = json.loads(response.text)
            if data.get("data"):
                return {
                    "股票代码": stock_code,
                    "股票名称": data["data"]["f14"],
                    "最新价": data["data"]["f2"],
                    "涨跌幅(%)": data["data"]["f3"],
                    "涨跌额": data["data"]["f4"],
                    "成交量(手)": data["data"]["f5"],
                    "成交额(万元)": data["data"]["f6"],
                    "换手率(%)": data["data"]["f8"],
                    "市盈率(动态)": data["data"]["f9"],
                    "市净率": data["data"]["f23"],
                    "振幅(%)": data["data"]["f7"],
                    "量比": data["data"]["f10"],
                    "委比(%)": data["data"]["f11"],
                    "开盘价": data["data"]["f17"],
                    "最高价": data["data"]["f15"],
                    "最低价": data["data"]["f16"],
                    "昨收价": data["data"]["f18"],
                    "涨停价": data["data"]["f20"],
                    "跌停价": data["data"]["f21"],
                    "总市值(亿)": data["data"]["f20"] if market_code == "0" else data["data"]["f21"],
                    "流通市值(亿)": data["data"]["f23"] if market_code == "0" else data["data"]["f24"],
                    "更新时间": data["data"]["f116"]
                }
        return None

    def get_hot_stocks(self, count: int = 10) -> Optional[List[Dict]]:
        """
        获取热门股票排行榜
        :param count: 要获取的数量
        :return: 包含热门股票信息的列表
        """
        url = "http://quote.eastmoney.com/center/hotstock.html"
        response = self._request_with_retry(url)
        
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            hot_table = soup.find("table", class_="table-awesom")
            if not hot_table:
                return None
                
            result = []
            rows = hot_table.find_all("tr")[1:count+1]  # 跳过表头
            for row in rows:
                cols = row.find_all("td")
                if len(cols) >= 8:
                    result.append({
                        "排名": cols[0].text.strip(),
                        "股票代码": cols[1].text.strip(),
                        "股票名称": cols[2].text.strip(),
                        "最新价": cols[3].text.strip(),
                        "涨跌幅(%)": cols[4].text.strip(),
                        "成交量(万手)": cols[5].text.strip(),
                        "成交额(亿元)": cols[6].text.strip(),
                        "热度指数": cols[7].text.strip()
                    })
            return result
        return None

    def get_sector_market(self) -> Optional[List[Dict]]:
        """
        获取行业板块行情
        :return: 包含行业板块名称、涨跌幅等信息的列表
        """
        url = "http://83.push2.eastmoney.com/api/qt/clist/get"
        params = {
            "pn": "1",
            "pz": "100",
            "po": "1",
            "np": "1",
            "ut": "bd1d9ddb00efe4882a3fe983e6937c",
            "fltt": "2",
            "invt": "2",
            "fid": "f3",
            "fs": "m:90 t:23",
            "fields": "f1,f2,f3,f4,f5,f6,f7,f12,f13,f14,f15,f16,f17,f18",
            "_": str(int(time.time() * 1000))
        }
        
        response = self._request_with_retry(url, params)
        if response:
            data = json.loads(response.text)
            if data.get("data", {}).get("diff"):
                return [
                    {
                        "板块代码": item["f12"],
                        "板块名称": item["f14"],
                        "最新价": item["f2"],
                        "涨跌幅(%)": item["f3"],
                        "涨跌额": item["f4"],
                        "成交量(手)": item["f5"],
                        "成交额(万元)": item["f6"],
                        "领涨股": item["f14"],
                        "领涨股涨跌幅(%)": item["f3"]
                    } 
                    for item in data["data"]["diff"]
                ]
        return None

    def get_capital_flow(self, stock_code: str) -> Optional[Dict]:
        """
        获取个股资金流向数据
        :param stock_code: 股票代码
        :return: 包含资金流向信息的字典
        """
        market_code = "0" if stock_code.startswith('6') else "1"
        url = f"http://push2.eastmoney.com/api/qt/stock/fflow/get"
        params = {
            "secid": f"{market_code}.{stock_code}",
            "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f20,f21,f22,f23,f24,f25,f26,f27,f28,f29,f30,f31,f32,f33,f34,f35,f36,f37,f38,f39,f40,f41,f42,f43,f44,f45,f46,f47,f48,f49,f50,f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64,f65,f66,f67,f68,f69,f70,f71,f72,f73,f74,f75,f76,f77,f78,f79,f80,f81,f82,f83,f84,f85,f86,f87,f88,f89,f90,f91,f92,f93,f94,f95,f96,f97,f98,f99,f100,f101,f102,f103,f104,f105,f106,f107,f108,f109,f110,f111,f112,f113,f114,f115,f116,f117,f118,f119,f120,f121,f122,f123,f124,f125,f126,f127,f128,f129,f130,f131,f132,f133,f134,f135,f136,f137,f138,f139,f140,f141,f142,f143,f144,f145,f146,f147,f148,f149,f150,f151,f152,f153,f154,f155,f156,f157,f158,f159,f160,f161,f162,f163,f164,f165,f166,f167,f168,f169,f170,f171,f172,f173,f174,f175,f176,f177,f178,f179,f180,f181,f182,f183,f184,f185,f186,f187,f188,f189,f190,f191,f192,f193,f194,f195,f196,f197,f198,f199,f200,f201,f202,f203,f204,f205,f206,f207,f208,f209,f210,f211,f212,f213,f214,f215,f216,f217,f218,f219,f220,f221,f222,f223,f224,f225,f226,f227,f228,f229,f230,f231,f232,f233,f234,f235,f236,f237,f238,f239,f240,f241,f242,f243,f244,f245,f246,f247,f248,f249,f250,f251,f252,f253,f254,f255,f256,f257,f258,f259,f260,f261,f262,f263,f264,f265,f266,f267,f268,f269,f270,f271,f272,f273,f274,f275,f276,f277,f278,f279,f280,f281,f282,f283,f284,f285,f286,f287,f288,f289,f290,f291,f292,f293,f294,f295,f296,f297,f298,f299,f300",
            "_": str(int(time.time() * 1000))
        }
        
        response = self._request_with_retry(url, params)
        if response:
            data = json.loads(response.text)
            if data.get("data"):
                return {
                    "股票代码": stock_code,
                    "今日主力净流入(万元)": data["data"]["f6"],
                    "今日超大单净流入(万元)": data["data"]["f7"],
                    "今日大单净流入(万元)": data["data"]["f8"],
                    "今日中单净流入(万元)": data["data"]["f9"],
                    "今日小单净流入(万元)": data["data"]["f10"],
                    "主力净流入占比(%)": data["data"]["f11"],
                    "5日主力净流入(万元)": data["data"]["f12"],
                    "10日主力净流入(万元)": data["data"]["f13"]
                }
        return None

    def get_stock_news(self, stock_code: str, count: int = 5) -> Optional[List[Dict]]:
        """
        获取个股相关新闻资讯
        :param stock_code: 股票代码
        :param count: 要获取的新闻数量
        :return: 包含新闻标题、时间、链接的列表
        """
        url = "http://so.eastmoney.com/news/s"
        params = {
            "keyword": stock_code,
            "pageindex": "1",
            "pagesize": str(count)
        }
        
        response = self._request_with_retry(url, params)
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            news_list = soup.find_all("div", class_="news-item")
            
            result = []
            for item in news_list[:count]:
                title_tag = item.find("a")
                time_tag = item.find("span", class_="time")
                
                if title_tag and time_tag:
                    result.append({
                        "标题": title_tag.text.strip(),
                        "链接": title_tag.get("href", ""),
                        "发布时间": time_tag.text.strip()
                    })
            return result
        return None

    def get_market_overview(self) -> Optional[Dict]:
        """
        获取市场整体概况
        :return: 包含各主要指数、涨跌家数等信息的字典
        """
        url = "http://quote.eastmoney.com/center/gridlist.html#hs_a_board"
        response = self._request_with_retry(url)
        
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 获取市场整体数据
            market_summary = {}
            
            # 主要指数数据
            index_data = {}
            indices = [
                ("上证指数", "000001"),
                ("深证成指", "399001"),
                ("创业板指", "399006"),
                ("科创50", "000688")
            ]
            
            for name, code in indices:
                index_quote = self.get_index_quote(code)
                if index_quote:
                    index_data[name] = index_quote
            
            # 获取涨跌家数统计
            market_stats = soup.find("div", class_="market-stats")
            if market_stats:
                stats_items = market_stats.find_all("li")
                for item in stats_items:
                    label = item.find("span", class_="label").text.strip()
                    value = item.find("span", class_="value").text.strip()
                    market_summary[label] = value
            
            return {
                "主要指数": index_data,
                "市场统计": market_summary,
                "更新时间": time.strftime("%Y-%m-%d %H:%M:%S")
            }
        return None
    