# simple_db.py
import os
import json

# MicroPython 兼容：定义 stat 常量
S_IFDIR = 0x4000  # 目录标志

class SimpleDB:
    """
    简单的基于文件系统的 JSON 数据库。
    每条记录以 key.json 形式存储在指定目录中。
    支持懒加载、缓存、原子写入，适用于 MicroPython 和标准 Python。
    """

    def __init__(self, db_dir='database'):
        self.db_dir = db_dir
        self._cache = {}   # 缓存已加载的数据 {key: data}
        self._keys = set() # 当前存在的所有键（文件名去.json）
        self._initialized = False

    def _ensure_dir(self):
        """确保数据库目录存在，并扫描一次文件"""
        if self._initialized:
            return
        try:
            os.mkdir(self.db_dir)
        except OSError:
            pass  # 已存在或无法创建
        self._scan_files()
        self._initialized = True

    def _scan_files(self):
        """扫描目录，构建 keys 集合"""
        self._keys.clear()
        try:
            for name in os.listdir(self.db_dir):
                full_path = f"{self.db_dir}/{name}"
                try:
                    # 检查是否为普通文件（非目录）
                    if not (os.stat(full_path)[0] & S_IFDIR):
                        if name.endswith('.json'):
                            stem = name[:-5]  # 去掉 .json 后缀
                            self._keys.add(stem)
                except OSError:
                    continue
        except OSError as e:
            raise OSError(f"无法读取数据库目录 '{self.db_dir}': {e}")

    def _get_filepath(self, key):
        """获取文件路径"""
        return f"{self.db_dir}/{key}.json"

    def put(self, key, data):
        """
        存储数据（支持嵌套字典等可序列化对象）
        :param key: str, 键名（将作为文件名）
        :param data: 可被 json.dumps 的对象
        """
        self._ensure_dir()
        filepath = self._get_filepath(key)
        temp_path = filepath + '.tmp'  # 临时文件用于原子写入

        try:
            with open(temp_path, 'w') as f:
                f.write(json.dumps(data))
            # 替换旧文件
            try:
                os.remove(filepath)
            except OSError:
                pass
            os.rename(temp_path, filepath)
        except Exception as e:
            try:
                os.remove(temp_path)
            except OSError:
                pass
            raise IOError(f"写入失败 '{filepath}': {e}")

        # 更新内存状态
        self._cache[key] = data
        self._keys.add(key)

    def get(self, key, default=None):
        """
        获取数据，不存在时返回 default
        :param key: str
        :param default: 默认值
        :return: 数据或 default
        """
        self._ensure_dir()
        if key not in self._keys:
            return default

        # 先查缓存
        if key in self._cache:
            return self._cache[key]

        # 缓存未命中，从文件读取
        filepath = self._get_filepath(key)
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            self._cache[key] = data  # 加入缓存
            return data
        except Exception as e:
            print(f"读取失败 '{filepath}': {e}")
            return default

    def delete(self, key):
        """删除某条记录"""
        self._ensure_dir()
        filepath = self._get_filepath(key)
        try:
            os.remove(filepath)
            self._keys.discard(key)
            self._cache.pop(key, None)
            return True
        except OSError:
            return False

    def has(self, key):
        """判断 key 是否存在"""
        self._ensure_dir()
        return key in self._keys

    def keys(self):
        """返回所有键的列表"""
        self._ensure_dir()
        return list(self._keys)

    def clear_cache(self):
        """清空内存缓存"""
        self._cache.clear()

    def sync(self):
        """重新扫描目录，同步外部变更"""
        self._scan_files()

    # -----------------------------
    # 字典风格访问支持
    # -----------------------------
    def __getitem__(self, key):
        result = self.get(key)
        if result is None and not self.has(key):
            raise KeyError(key)
        return result

    def __setitem__(self, key, value):
        self.put(key, value)

    def __delitem__(self, key):
        if not self.delete(key):
            raise KeyError(key)

    def __contains__(self, key):
        return self.has(key)

    def __len__(self):
        self._ensure_dir()
        return len(self._keys)

    def __iter__(self):
        self._ensure_dir()
        return iter(self._keys)
