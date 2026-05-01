import os
import json
from typing import Optional, Dict, Any, List
from openai import OpenAI, AsyncOpenAI
from sqlalchemy.orm import Session
from ..config import settings
from ..models.settings import LLMProvider
from ..services.settings_service import SettingsService


class AIService:
    def __init__(self, db: Optional[Session] = None):
        self.db = db
        self._client = None
        self._async_client = None
        self._provider = None
        self._temperature = settings.openai_temperature
        self._max_tokens = settings.openai_max_tokens

        self._initialize_client()

    def _initialize_client(self):
        if self.db:
            settings_service = SettingsService(self.db)
            settings_service.init_default_providers()
            default_provider = settings_service.get_default_provider()

            if default_provider and default_provider.api_key:
                self._provider = default_provider
                self._setup_client_from_provider(default_provider)
                return

        if settings.openai_api_key:
            self._provider = type('Provider', (), {
                'name': 'openai',
                'display_name': 'OpenAI',
                'base_url': 'https://api.openai.com/v1',
                'api_key': settings.openai_api_key,
                'default_model': settings.openai_model
            })()
            self._setup_client_from_provider(self._provider)
            return

        self._client = None
        self._async_client = None

    def _setup_client_from_provider(self, provider: LLMProvider):
        client_kwargs = {
            "base_url": provider.base_url,
            "api_key": provider.api_key or "dummy-key",
        }

        self._client = OpenAI(**client_kwargs)
        self._async_client = AsyncOpenAI(**client_kwargs)

    def is_available(self) -> bool:
        return self._client is not None and self._provider is not None

    def get_current_provider(self) -> Optional[Dict[str, Any]]:
        if not self._provider:
            return None
        return {
            "name": self._provider.name,
            "display_name": self._provider.display_name,
            "base_url": self._provider.base_url,
            "default_model": self._provider.default_model,
            "has_api_key": bool(self._provider.api_key)
        }

    def _create_completion(self, messages: List[Dict[str, str]], **kwargs) -> str:
        if not self.is_available():
            raise ValueError("AI service is not configured. Please configure an LLM provider in settings.")

        model = kwargs.get("model", self._provider.default_model)

        response = self._client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=kwargs.get("temperature", self._temperature),
            max_tokens=kwargs.get("max_tokens", self._max_tokens),
            response_format=kwargs.get("response_format", None)
        )

        return response.choices[0].message.content

    async def _create_completion_async(self, messages: List[Dict[str, str]], **kwargs) -> str:
        if not self.is_available():
            raise ValueError("AI service is not configured. Please configure an LLM provider in settings.")

        model = kwargs.get("model", self._provider.default_model)

        response = await self._async_client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=kwargs.get("temperature", self._temperature),
            max_tokens=kwargs.get("max_tokens", self._max_tokens),
            response_format=kwargs.get("response_format", None)
        )

        return response.choices[0].message.content

    def generate_summary(self, paper_text: str, summary_type: str = "standard") -> Dict[str, Any]:
        if summary_type == "standard":
            return self._generate_standard_summary(paper_text)
        elif summary_type == "detailed":
            return self._generate_detailed_summary(paper_text)
        elif summary_type == "structured":
            return self._generate_structured_summary(paper_text)
        else:
            return self._generate_standard_summary(paper_text)

    def _generate_standard_summary(self, paper_text: str) -> Dict[str, Any]:
        system_prompt = """
你是一位专业的学术论文阅读助手。请对以下论文进行摘要生成，要求：
1. 保持学术严谨性
2. 突出核心贡献和创新点
3. 语言简洁明了
4. 字数控制在300-500字

请以JSON格式输出，包含以下字段：
- content: 摘要内容（字符串）
- key_points: 核心要点列表（数组）
"""

        user_prompt = f"请对以下论文进行摘要：\n\n{paper_text[:8000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def _generate_detailed_summary(self, paper_text: str) -> Dict[str, Any]:
        system_prompt = """
你是一位专业的学术论文阅读助手。请对以下论文进行详细摘要，要求：
1. 深入分析研究背景和问题
2. 详细描述研究方法和技术路线
3. 全面总结实验结果和主要发现
4. 提炼核心贡献和创新点
5. 分析研究的局限性和未来方向

请以JSON格式输出，包含以下字段：
- content: 详细摘要内容（字符串）
- research_objectives: 研究目标（字符串）
- methodology: 研究方法（字符串）
- results: 实验结果（字符串）
- conclusions: 结论（字符串）
- key_points: 核心要点列表（数组）
"""

        user_prompt = f"请对以下论文进行详细摘要：\n\n{paper_text[:12000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def _generate_structured_summary(self, paper_text: str) -> Dict[str, Any]:
        system_prompt = """
你是一位专业的学术论文阅读助手。请对以下论文进行结构化分析，按照学术论文的标准结构进行拆解：

请以JSON格式输出，包含以下字段：
- content: 整体概述（字符串）
- key_points: 核心要点列表（数组）
- research_objectives: 研究目标和问题（字符串）
- methodology: 研究方法和技术路线（字符串）
- results: 主要实验结果和发现（字符串）
- conclusions: 结论和意义（字符串）
"""

        user_prompt = f"请对以下论文进行结构化摘要：\n\n{paper_text[:10000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def analyze_paper(self, paper_text: str, analysis_type: str = "deep") -> Dict[str, Any]:
        if analysis_type == "deep":
            return self._analyze_deep(paper_text)
        elif analysis_type == "methodology":
            return self._analyze_methodology(paper_text)
        elif analysis_type == "contribution":
            return self._analyze_contribution(paper_text)
        else:
            return self._analyze_deep(paper_text)

    def _analyze_deep(self, paper_text: str) -> Dict[str, Any]:
        system_prompt = """
你是一位资深的学术研究人员，负责对论文进行深度分析。请从多个维度对以下论文进行全面分析：

1. 结构分析：论文的组织结构是否合理，逻辑是否清晰
2. 方法分析：研究方法的创新性、科学性和可行性
3. 贡献分析：论文的主要贡献和创新点
4. 局限性分析：研究的不足之处和潜在问题
5. 未来方向：基于该研究可以拓展的研究方向

请以JSON格式输出，包含以下字段：
- content: 整体分析概述（字符串）
- structure_analysis: 结构分析对象，包含 strength 和 weakness 字段
- methodology_analysis: 方法分析（字符串）
- contribution_analysis: 贡献分析（字符串）
- limitations_analysis: 局限性分析（字符串）
- future_directions: 未来研究方向（字符串）
- technical_terms: 关键技术术语列表，每个术语包含 term 和 explanation 字段
"""

        user_prompt = f"请对以下论文进行深度分析：\n\n{paper_text[:12000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def _analyze_methodology(self, paper_text: str) -> Dict[str, Any]:
        system_prompt = """
你是一位研究方法论专家。请重点分析以下论文的研究方法部分，包括：

1. 研究设计和技术路线
2. 数据收集和处理方法
3. 实验设计和评估方法
4. 方法的创新性和科学性
5. 方法的可复现性和可扩展性

请以JSON格式输出，包含以下字段：
- content: 方法分析概述（字符串）
- methodology_analysis: 详细的方法分析（字符串）
- technical_terms: 关键技术术语列表
"""

        user_prompt = f"请分析以下论文的研究方法：\n\n{paper_text[:10000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def _analyze_contribution(self, paper_text: str) -> Dict[str, Any]:
        system_prompt = """
你是一位学术评价专家。请重点分析以下论文的学术贡献：

1. 理论贡献：对相关领域理论的发展
2. 技术贡献：技术方法的创新
3. 应用贡献：实际应用价值
4. 学术影响力：对后续研究的启发

请以JSON格式输出，包含以下字段：
- content: 贡献分析概述（字符串）
- contribution_analysis: 详细的贡献分析（字符串）
- key_points: 核心贡献列表
"""

        user_prompt = f"请分析以下论文的学术贡献：\n\n{paper_text[:10000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def compare_papers(self, papers_data: List[Dict[str, Any]], comparison_type: str = "comprehensive") -> Dict[str, Any]:
        if comparison_type == "comprehensive":
            return self._compare_comprehensive(papers_data)
        elif comparison_type == "methodology":
            return self._compare_methodology(papers_data)
        elif comparison_type == "results":
            return self._compare_results(papers_data)
        else:
            return self._compare_comprehensive(papers_data)

    def _compare_comprehensive(self, papers_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        papers_text = "\n\n".join([
            f"【论文 {i+1}: {p.get('title', '未知标题')}】\n{p.get('text', '')[:6000]}"
            for i, p in enumerate(papers_data)
        ])

        system_prompt = """
你是一位学术研究综述专家。请对以下多篇论文进行全面对比分析：

分析维度：
1. 研究背景和问题：各论文研究的背景和问题是否一致？有何异同？
2. 研究目标：各论文的研究目标有何不同？
3. 研究方法：各论文采用的方法有何异同？各自的优缺点？
4. 实验结果：各论文的实验结果如何？有何差异？
5. 核心贡献：各论文的主要贡献是什么？
6. 研究局限性：各论文有哪些局限性？
7. 综合评估：这些论文在研究领域中的位置和相互关系

请以JSON格式输出，包含以下字段：
- overview: 总体对比分析概述（字符串）
- similarities: 各论文的相似之处列表（数组）
- differences: 各论文的不同之处列表（数组）
- methodologies_comparison: 研究方法对比（字符串）
- results_comparison: 实验结果对比（字符串）
- contributions_comparison: 学术贡献对比（字符串）
- research_gaps: 研究空白和待解决问题列表（数组）
- future_research_directions: 未来研究方向建议（字符串）
"""

        user_prompt = f"请对以下论文进行综合对比分析：\n\n{papers_text}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"}, max_tokens=8000)
        return json.loads(result)

    def _compare_methodology(self, papers_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        papers_text = "\n\n".join([
            f"【论文 {i+1}: {p.get('title', '未知标题')}】\n{p.get('text', '')[:6000]}"
            for i, p in enumerate(papers_data)
        ])

        system_prompt = """
你是一位研究方法论专家。请重点对比以下多篇论文的研究方法：

对比维度：
1. 方法设计的创新性
2. 技术路线的合理性
3. 实验设计的科学性
4. 方法的可复现性
5. 方法的优势和局限性

请以JSON格式输出，包含以下字段：
- overview: 方法对比概述（字符串）
- methodologies_comparison: 详细的方法对比分析（字符串）
- similarities: 方法的相似之处
- differences: 方法的不同之处
"""

        user_prompt = f"请对比以下论文的研究方法：\n\n{papers_text}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def _compare_results(self, papers_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        papers_text = "\n\n".join([
            f"【论文 {i+1}: {p.get('title', '未知标题')}】\n{p.get('text', '')[:6000]}"
            for i, p in enumerate(papers_data)
        ])

        system_prompt = """
你是一位学术成果评估专家。请重点对比以下多篇论文的实验结果和发现：

对比维度：
1. 实验设计的对比
2. 主要结果的差异
3. 结论的可信度
4. 结果的创新性
5. 对领域的贡献

请以JSON格式输出，包含以下字段：
- overview: 结果对比概述（字符串）
- results_comparison: 详细的结果对比分析（字符串）
- similarities: 结果的相似之处
- differences: 结果的不同之处
"""

        user_prompt = f"请对比以下论文的实验结果：\n\n{papers_text}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"})
        return json.loads(result)

    def generate_literature_review(self, papers_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        papers_text = "\n\n".join([
            f"【论文 {i+1}: {p.get('title', '未知标题')}】\n{p.get('text', '')[:5000]}"
            for i, p in enumerate(papers_data)
        ])

        system_prompt = """
你是一位学术综述撰写专家。请基于以下多篇论文，撰写一篇高质量的文献综述。

综述要求：
1. 清晰的研究背景和问题陈述
2. 系统的研究方法分类和对比
3. 关键成果和发现的总结
4. 研究趋势和发展方向的分析
5. 研究空白和待解决问题的识别

请以JSON格式输出，包含以下字段：
- content: 完整的文献综述内容（字符串）
- overview: 综述概述（字符串）
- research_gaps: 研究空白列表（数组）
- future_research_directions: 未来研究方向（字符串）
"""

        user_prompt = f"请基于以下论文撰写文献综述：\n\n{papers_text}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        result = self._create_completion(messages, response_format={"type": "json_object"}, max_tokens=8000)
        return json.loads(result)

    def answer_question(self, question: str, context: str) -> str:
        system_prompt = """
你是一位专业的学术助手。请基于提供的论文内容，回答用户的问题。要求：
1. 答案必须基于提供的上下文
2. 如果答案在上下文中不存在，请明确说明
3. 保持学术严谨性和准确性
4. 语言简洁明了
"""

        user_prompt = f"问题：{question}\n\n论文内容：\n{context[:12000]}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        return self._create_completion(messages)
