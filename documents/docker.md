# Docker 学习笔记

## 目录
1. [安装 Docker](#安装-docker)
2. [基本概念](#基本概念)
3. [常用命令](#常用命令)
4. [容器资源限制](#容器资源限制)
5. [Docker Compose](#docker-compose)

## 安装 Docker

### Windows
1. 下载 Docker Desktop：https://www.docker.com/products/docker-desktop
2. 安装并重启电脑
3. 验证安装：`docker --version`

### Linux (Ubuntu)
```bash
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io
sudo docker run hello-world
```

## 基本概念

- **镜像 (Image)**：只读模板，用于创建容器
- **容器 (Container)**：镜像的运行实例
- **Dockerfile**：定义如何构建镜像的文本文件
- **仓库 (Registry)**：存储和分发镜像的地方，如 Docker Hub

## 常用命令

```bash
# 镜像管理
docker pull nginx          # 拉取镜像
docker images              # 列出本地镜像
docker rmi image_id        # 删除镜像

# 容器管理
docker run -d -p 80:80 nginx   # 后台运行并映射端口
docker ps                      # 列出运行中的容器
docker ps -a                   # 列出所有容器
docker stop container_id       # 停止容器
docker rm container_id         # 删除容器

# 查看日志
docker logs container_id
docker logs -f container_id    # 实时跟踪
```

## 容器资源限制

### 限制内存
```bash
# 限制容器内存为 512MB
docker run -m 512m nginx

# 限制内存 + swap 总量为 1GB
docker run -m 512m --memory-swap 1g nginx

# 禁止 OOM Killer（内存不足时不杀死进程）
docker run -m 512m --oom-kill-disable nginx
```

### 限制 CPU
```bash
# 限制使用 0.5 个 CPU
docker run --cpus="0.5" nginx

# 限制使用特定 CPU 核心
docker run --cpuset-cpus="0,1" nginx
```

### 限制磁盘 IO
```bash
# 限制读速率
docker name read_bps /dev/sda:10mb

# 限制写速率
docker write_bps /dev/sda:10mb
```

## Docker Compose

### 基本配置示例

```yaml
version: '3.8'
services:
  web:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./html:/usr/share/nginx/html
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '0.5'

  db:
    image: postgres:14
    environment:
      POSTGRES_PASSWORD: example
    volumes:
      - db_data:/var/lib/postgresql/data

volumes:
  db_data:
```

### 常用命令
```bash
docker-compose up -d        # 后台启动
docker-compose down         # 停止并删除
docker-compose logs -f      # 查看日志
docker-compose restart      # 重启服务
```
