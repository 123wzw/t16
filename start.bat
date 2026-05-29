@echo off
chcp 65001 >nul
echo ========================================
echo   法智搜 - 法律垂直搜索引擎 启动脚本
echo ========================================
echo.

echo [1/5] 启动 Neo4j 和 Elasticsearch...
docker-compose up -d neo4j elasticsearch
echo 等待服务就绪 (30秒)...
timeout /t 30 /nobreak >nul

echo [2/5] 安装依赖...
cd backend
pip install -r requirements.txt -q

echo [3/5] 构建知识图谱与 Elasticsearch 索引...
python -m scripts.build_graph
if errorlevel 1 (
    echo 知识图谱构建失败，请检查 Neo4j 连接
    pause
    exit /b 1
)
python -m scripts.build_es_index
if errorlevel 1 (
    echo ES 索引构建失败，请检查 Elasticsearch 连接
    pause
    exit /b 1
)

echo [4/5] 构建 BERT 语义向量索引 (首次运行需下载模型)...
python -m scripts.build_faiss_index
if errorlevel 1 (
    echo 语义向量索引构建失败，系统将仅使用图谱+全文检索模式运行
    echo 可稍后手动运行: python -m scripts.build_faiss_index
)

echo [5/5] 启动后端服务...
start "Legal Search Backend" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

echo.
echo ========================================
echo   服务已启动:
echo   后端 API:  http://localhost:8000
echo   API 文档:  http://localhost:8000/docs
echo   Neo4j:     http://localhost:7474
echo   ES:        http://localhost:9200
echo ========================================
echo.
echo 前端开发服务器请另行启动:
echo   cd frontend ^&^& npm install ^&^& npm run dev
pause
