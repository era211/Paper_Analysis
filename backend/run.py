import uvicorn
import os
from pathlib import Path


def main():
    env_file = Path(__file__).parent / ".env"
    if not env_file.exists():
        env_example = Path(__file__).parent / ".env.example"
        if env_example.exists():
            import shutil
            shutil.copy(env_example, env_file)
            print(f"已创建环境配置文件: {env_file}")
            print("请编辑该文件配置您的OpenAI API密钥等信息")

    upload_dir = Path(__file__).parent / "uploads"
    upload_dir.mkdir(exist_ok=True)

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()
