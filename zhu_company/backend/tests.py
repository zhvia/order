# -*- coding: utf-8 -*-
from django.test import TestCase

# Create your tests here.

import asyncio
import aiohttp
from charset_normalizer import from_bytes

async def fetch(session, url):
    try:
        async with session.get(url) as response:
            response.raise_for_status()  # 如果状态码不是200，抛异常
            raw = await response.read()  # 读取二进制数据
            # with open('a.jpg', 'wb') as f:
            #     f.write(raw)
            decoded = from_bytes(raw).best()
            
            return decoded
    except Exception as e:
        return e  # 返回异常对象，便于调试

async def main(urls):
    # 设置足够的超时
    timeout = aiohttp.ClientTimeout(total=60)  # 总超时60秒，足够10个1秒延迟
    async with aiohttp.ClientSession(timeout=timeout) as session:
        tasks = [fetch(session, url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results

# 测试URL
urls = ["https://www.demlution.com/captcha/image/cfbd998bf8109576f922f318e6ab28d32594b16f/"] * 500
while 1:
    results = asyncio.run(main(urls))
    
    # 统计和打印详情
    success = [r for r in results if not isinstance(r, Exception)]
    errors = [r for r in results if isinstance(r, Exception)]
    
    print(f"成功完成了 {len(success)} 个请求")
    print(f"失败了 {len(errors)} 个请求")
    
    # 打印错误详情（帮你定位）
    for i, err in enumerate(errors):
        print(f"失败请求 {i}: {type(err).__name__}: {err}")
