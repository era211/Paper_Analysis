from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from ..models.settings import LLMProvider
from ..schemas.settings import LLMProviderCreate, LLMProviderUpdate
from openai import OpenAI


class SettingsService:
    def __init__(self, db: Session):
        self.db = db

    DEFAULT_PROVIDERS = [
        {
            "name": "openai",
            "display_name": "OpenAI",
            "base_url": "https://api.openai.com/v1",
            "default_model": "gpt-4-turbo-preview",
            "description": "OpenAI GPT系列模型",
            "is_active": True,
            "is_default": False
        },
        {
            "name": "deepseek",
            "display_name": "DeepSeek",
            "base_url": "https://api.deepseek.com/v1",
            "default_model": "deepseek-chat",
            "description": "DeepSeek大语言模型",
            "is_active": True,
            "is_default": False
        },
        {
            "name": "zhipu",
            "display_name": "智谱AI",
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "default_model": "glm-4",
            "description": "智谱AI大语言模型",
            "is_active": True,
            "is_default": False
        },
        {
            "name": "qwen",
            "display_name": "阿里通义千问",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "default_model": "qwen-max",
            "description": "阿里通义千问大语言模型",
            "is_active": True,
            "is_default": False
        },
        {
            "name": "ollama",
            "display_name": "Ollama (本地)",
            "base_url": "http://localhost:11434/v1",
            "default_model": "llama3",
            "description": "本地Ollama模型服务",
            "is_active": True,
            "is_default": False
        }
    ]

    def init_default_providers(self):
        existing_providers = self.db.query(LLMProvider).all()
        existing_names = {p.name for p in existing_providers}

        for provider_data in self.DEFAULT_PROVIDERS:
            if provider_data["name"] not in existing_names:
                provider = LLMProvider(**provider_data)
                self.db.add(provider)

        self.db.commit()

    def get_all_providers(self, include_inactive: bool = False) -> List[LLMProvider]:
        query = self.db.query(LLMProvider)
        if not include_inactive:
            query = query.filter(LLMProvider.is_active == True)
        return query.order_by(LLMProvider.is_default.desc(), LLMProvider.created_at.asc()).all()

    def get_provider(self, provider_id: int) -> Optional[LLMProvider]:
        return self.db.query(LLMProvider).filter(LLMProvider.id == provider_id).first()

    def get_provider_by_name(self, name: str) -> Optional[LLMProvider]:
        return self.db.query(LLMProvider).filter(LLMProvider.name == name).first()

    def get_default_provider(self) -> Optional[LLMProvider]:
        return self.db.query(LLMProvider).filter(
            LLMProvider.is_default == True,
            LLMProvider.is_active == True
        ).first()

    def create_provider(self, provider_data: LLMProviderCreate) -> LLMProvider:
        existing = self.get_provider_by_name(provider_data.name)
        if existing:
            raise ValueError(f"Provider with name '{provider_data.name}' already exists")

        if provider_data.is_default:
            self._clear_default()

        provider = LLMProvider(**provider_data.model_dump())
        self.db.add(provider)
        self.db.commit()
        self.db.refresh(provider)
        return provider

    def update_provider(self, provider_id: int, provider_data: LLMProviderUpdate) -> Optional[LLMProvider]:
        provider = self.get_provider(provider_id)
        if not provider:
            return None

        update_data = provider_data.model_dump(exclude_unset=True)

        if update_data.get("is_default", False):
            self._clear_default()

        for key, value in update_data.items():
            if hasattr(provider, key) and value is not None:
                setattr(provider, key, value)

        self.db.commit()
        self.db.refresh(provider)
        return provider

    def delete_provider(self, provider_id: int) -> bool:
        provider = self.get_provider(provider_id)
        if not provider:
            return False

        self.db.delete(provider)
        self.db.commit()
        return True

    def _clear_default(self):
        self.db.query(LLMProvider).update(
            {LLMProvider.is_default: False},
            synchronize_session=False
        )
        self.db.commit()

    def set_default_provider(self, provider_id: int) -> Optional[LLMProvider]:
        provider = self.get_provider(provider_id)
        if not provider:
            return None

        self._clear_default()
        provider.is_default = True
        self.db.commit()
        self.db.refresh(provider)
        return provider

    def test_provider_connection(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        test_message: str = "Hello, please respond with a simple greeting."
    ) -> Dict[str, Any]:
        try:
            client_kwargs = {
                "base_url": base_url,
            }
            if api_key:
                client_kwargs["api_key"] = api_key
            else:
                client_kwargs["api_key"] = "dummy-key"

            client = OpenAI(**client_kwargs)

            test_model = model or "gpt-3.5-turbo"

            response = client.chat.completions.create(
                model=test_model,
                messages=[{"role": "user", "content": test_message}],
                max_tokens=100
            )

            return {
                "success": True,
                "message": response.choices[0].message.content,
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "message": None,
                "error": str(e)
            }
