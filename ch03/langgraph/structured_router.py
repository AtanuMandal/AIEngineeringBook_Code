import os
from typing import Literal

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class MessageClassification(BaseModel):
    category: Literal["incident", "feature_request", "question"] = Field(
        description="The category that best fits the incoming message."
    )
    urgency: Literal["low", "medium", "high"]
    response_style: Literal["brief", "standard", "detailed"]


classifier = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
).with_structured_output(MessageClassification)


if __name__ == "__main__":
    result = classifier.invoke(
        """
        Classify the following message for an internal engineering assistant.

        Message:
        Our production deployment is failing in the payments service and orders are backing up.
        """.strip()
    )
    print(result.model_dump_json(indent=2))
