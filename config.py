import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic

load_dotenv()

# ENVIRONMENT
ENV = os.getenv("ENV", "development")
# API Keys
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Pipeline thresholds
confidence_threshold = 0.7
top_k_retrieval = 3

# ENVIRONMENT
Models = {
    "development": {"extraction": "claude-haiku-4-5", "reasoning": "claude-sonnet-4-5"}
}
# TASKS DEFAUTS TEMPERATURE
TASKS_DEFAULT = {
    "extraction": {"temperature": 0.2,
    "max_tokens": 1000},
    "reasoning": {"temperature": 0.7,
    "max_tokens": 1000}
}

class ModelParams(BaseModel):
    temperature: float = Field(
        default=1.0, ge=0.0, le=2.0, description="sampling temparature for the model"
    )
    max_tokens: int = Field(
        default=1000, ge=1, le=2500, description="max tokens for model response"
    )


class ModelRegistry:
    "Entry point for langchain model"

    @staticmethod
    def get_model(
        task: str = "reasoning", env: str = "development", **overrides
    ) -> dict:
        if env not in Models:
            raise ValueError(f"Environment '{env}' not found in model registry.")
        if task not in Models[env]:
            raise ValueError(
                f"Task '{task}' not found in environment '{env}' in model registry."
            )

        task_defaults = TASKS_DEFAULT.get(task, {})
        merged_params = {**task_defaults, **overrides}
        params = ModelParams(**merged_params)

        model_id = Models[env][task]

        if env == "development":
            return ChatAnthropic(
                model=model_id,
                temperature=params.temperature,
                max_tokens=params.max_tokens,
                anthropic_api_key=ANTHROPIC_API_KEY,
            )
        return {"model_id": model_id, **params}
