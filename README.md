# SimpleDB - 轻量级文件式 JSON 数据库

`SimpleDB` 是一个简单、高效、适用于 MicroPython 和标准 Python 的基于文件系统的 JSON 数据库存储模块。它将每个数据条目保存为独立的 `.json` 文件，适合嵌入式设备、配置管理、小型 IoT 项目等场景。

## 📦 特性

- ✅ **无需依赖**：仅使用 `os` 和 `json` 标准库
- ✅ **自动创建数据库目录**
- ✅ **懒加载（Lazy Load）**：只在访问时读取文件，节省内存
- ✅ **内存缓存**：重复访问不重复读文件
- ✅ **原子写入**：写入时使用临时文件，防止断电损坏数据
- ✅ **字典式操作**：支持 `db['key']`、`'key' in db` 等语法
- ✅ **兼容 MicroPython**：适用于 ESP32、RP2040 等资源受限设备

## 🚀 快速使用

### 1. 安装（无需安装）

只需将 `simple_db.py` 放入你的项目目录即可。

### 2. 基本用法

```python
from simple_db import SimpleDB

# 初始化数据库（数据将保存在 'database' 目录下）
db = SimpleDB('database')

# 写入数据
db['user1'] = {
    'name': '张三',
    'age': 30,
    'city': '北京'
}

# 读取数据
print(db['user1'])  # 输出: {'name': '张三', 'age': 30, 'city': '北京'}

# 判断是否存在
if 'user1' in db:
    print("用户存在")

# 获取所有键
print(db.keys())  # 输出: ['user1']

# 删除数据
del db['user1']

# 遍历所有数据
for key in db:
    print(f"{key}: {db[key]}")
```

## 🗂️ 数据存储结构

数据以 `key.json` 形式存储在指定目录中：

```
database/
├── user1.json
├── config.json
└── ...
```

例如：`db['user1'] = {...}` 会创建文件 `database/user1.json`。

## 🛠️ API 接口

| 方法 | 说明 |
|------|------|
| `db.put(key, data)` | 存储数据 |
| `db.get(key, default)` | 获取数据，不存在返回 default |
| `db['key'] = value` | 设置数据（字典语法） |
| `db['key']` | 获取数据 |
| `del db['key']` | 删除数据 |
| `'key' in db` | 判断 key 是否存在 |
| `db.keys()` | 返回所有 key 列表 |
| `db.delete(key)` | 删除指定 key |
| `db.has(key)` | 判断是否存在 |
| `len(db)` | 获取条目数量 |
| `db.clear_cache()` | 清空内存缓存 |
| `db.sync()` | 重新扫描目录（同步外部修改） |

## 💡 适用场景

- 嵌入式设备配置存储（如 WiFi 设置、用户偏好）
- 小型 Web 项目后端数据存储
- IoT 设备本地缓存
- 快速原型开发

## 📄 许可

MIT License - 可自由使用、修改、分发。