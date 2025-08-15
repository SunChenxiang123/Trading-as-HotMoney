import time
from typing import Any, Dict, Optional

class Cache:
    """简单的内存缓存类，用于减少重复的API调用"""
    
    def __init__(self, ttl: int = 300):
        """
        初始化缓存
        :param ttl: 缓存过期时间(秒)，默认5分钟
        """
        self.ttl = ttl
        self.cache: Dict[str, Tuple[Any, float]] = {}  # 存储格式: {key: (value, 过期时间戳)}
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值
        :param key: 缓存键
        :return: 缓存值，如果不存在或已过期则返回None
        """
        if key in self.cache:
            value, expiry = self.cache[key]
            if time.time() < expiry:
                return value
            # 清理过期缓存
            del self.cache[key]
        return None
    
    def set(self, key: str, value: Any) -> None:
        """
        设置缓存值
        :param key: 缓存键
        :param value: 缓存值
        """
        expiry = time.time() + self.ttl
        self.cache[key] = (value, expiry)
    
    def delete(self, key: str) -> None:
        """
        删除缓存值
        :param key: 缓存键
        """
        if key in self.cache:
            del self.cache[key]
    
    def clear(self) -> None:
        """清空所有缓存"""
        self.cache.clear()
    
    def cleanup(self) -> None:
        """清理所有过期缓存"""
        current_time = time.time()
        expired_keys = [key for key, (_, expiry) in self.cache.items() if current_time >= expiry]
        for key in expired_keys:
            del self.cache[key]
    