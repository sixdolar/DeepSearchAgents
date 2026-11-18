
import uvicorn

if __name__ == "__main__":
    # 注意：这里的 "app.api.server:app" 指的是
    # app文件夹 -> api文件夹 -> server.py文件 -> 里面的 app 对象
    uvicorn.run(
        "app.api.server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )