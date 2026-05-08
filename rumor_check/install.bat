@echo off
echo ==============================================
echo 网络谣言辨识与事实核查智能助手 - 依赖安装脚本
echo ==============================================

echo.
echo 【步骤1】安装核心框架...
pip install streamlit==1.32.2 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
if %errorlevel% neq 0 (
    echo 安装失败，请检查网络后手动安装
    pause
    exit /b 1
)

echo.
echo 【步骤2】安装LangChain框架...
pip install langchain==0.1.10 langchain-community==0.0.28 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
if %errorlevel% neq 0 (
    echo 安装失败，请检查网络后手动安装
    pause
    exit /b 1
)

echo.
echo 【步骤3】安装向量数据库...
pip install faiss-cpu==1.8.0 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
if %errorlevel% neq 0 (
    echo 安装失败，请检查网络后手动安装
    pause
    exit /b 1
)

echo.
echo 【步骤4】安装文本嵌入模型...
pip install sentence-transformers==2.6.1 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
if %errorlevel% neq 0 (
    echo 安装失败，请检查网络后手动安装
    pause
    exit /b 1
)

echo.
echo 【步骤5】安装其他依赖...
pip install pydantic==2.6.1 python-dotenv==1.0.1 numpy==1.26.4 scikit-learn==1.4.1.post1 markdown==3.5.1 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=100
if %errorlevel% neq 0 (
    echo 安装失败，请检查网络后手动安装
    pause
    exit /b 1
)

echo.
echo ==============================================
echo ✅ 所有依赖安装成功！
echo ==============================================
echo.
echo 接下来可以运行：
echo streamlit run app.py
echo.
pause