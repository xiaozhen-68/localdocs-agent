# Redis 学习笔记

## 目录
1. [安装 Redis](#安装-redis)
2. [数据类型](#数据类型)
3. [常用命令](#常用命令)
4. [持久化](#持久化)
5. [内存管理](#内存管理)
6. [集群配置](#集群配置)

## 安装 Redis

### Windows
1. 下载：https://github.com/redis/redis/releases
2. 解压并运行 `redis-server.exe`

### Linux
```bash
sudo apt-get update
sudo apt-get install redis-server
sudo systemctl start redis
```

### Docker
```bash
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

## 数据类型

### String (字符串)
```bash
SET key value
GET key
INCR counter
SETEX key seconds value  # 设置过期时间
```

### List (列表)
```bash
LPUSH mylist value       # 左侧插入
RPUSH mylist value       # 右侧插入
LRANGE mylist 0 -1       # 获取所有元素
LPOP mylist              # 左侧弹出
RPOP mylist              # 右侧弹出
```

### Set (集合)
```bash
SADD myset member        # 添加成员
SMEMBERS myset           # 获取所有成员
SISMEMBER myset member   # 判断是否存在
SINTER set1 set2         # 交集
SUNION set1 set2         # 并集
```

### Hash (哈希)
```bash
HSET user:1 name "张三"
HSET user:1 age 25
HGET user:1 name
HGETALL user:1           # 获取所有字段
```

### ZSet (有序集合)
```bash
ZADD leaderboard 100 "玩家1"
ZADD leaderboard 200 "玩家2"
ZRANGE leaderboard 0 -1 WITHSCORE  # 按分数排序
```

## 常用命令

```bash
# 键管理
KEYS pattern              # 查找键（生产环境慎用）
EXPIRE key seconds        # 设置过期时间
TTL key                   # 查看剩余过期时间
DEL key                   # 删除键

# 服务器信息
INFO                      # 服务器统计信息
DBSIZE                    # 数据库键数量
FLUSHALL                  # 清空所有数据库（危险！）
```

## 持久化

### RDB (快照)
```bash
# 配置
save 900 1        # 900秒内有1次修改就保存
save 300 10       # 300秒内有10次修改就保存
save 60 10000     # 60秒内有10000次修改就保存
```

### AOF (日志)
```bash
appendonly yes
appendfsync everysec    # 每秒同步一次
appendfsync always      # 每次写入都同步
```

## 内存管理

### 配置最大内存
```bash
# redis.conf
maxmemory 256mb
maxmemory-policy allkeys-lru  # 内存淘汰策略
```

### 内存淘汰策略
- `volatile-lru`：从已设置过期时间的键中淘汰
- `allkeys-lru`：从所有键中淘汰（推荐）
- `volatile-ttl`：淘汰即将过期的键
- `noeviction`：不淘汰，返回错误

## 集群配置

### 主从复制
```bash
# 从节点配置
replicaof master-ip 6379
masterauth password
```

### Redis Sentinel（哨兵）
```bash
sentinel monitor mymaster 127.0.0.1 6379 1
sentinel down-after-milliseconds mymaster 5000
sentinel failover-timeout mymaster 10000
```

### Redis Cluster
```bash
# 启用集群模式
cluster-enabled yes
cluster-config-file nodes.conf
cluster-node-timeout 5000
```
