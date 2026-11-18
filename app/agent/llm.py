from langchain.chat_models import init_chat_model
import os

from dotenv import load_dotenv

# 通过load_dotenv()将.env中的变量加载为环境变量
# override=True表示：无论你当前的操作系统、终端或者虚拟环境中是否已经存在同名的环境变量，都会强行用 .env 文件里写的值去覆盖它
load_dotenv(override=True)

# 从环境变量读取配置
DEEPSEEK_API_KEY = os.getenv("ds_api_key")
DEEPSEEK_BASE_URL = os.getenv("ds_base_url")
DEEPSEEK_USERNAME = os.getenv("ds_model_name")

# 创建DeepSeek LLM
model = init_chat_model(
    api_key=DEEPSEEK_API_KEY,
    api_base=DEEPSEEK_BASE_URL,  # 注意：这里是api_base，不是base_url
    model=DEEPSEEK_USERNAME,
)