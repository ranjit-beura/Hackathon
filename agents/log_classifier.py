from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Literal

class Incident(BaseModel):
    timestamp: str = Field(description="When the issue occurred")
    service: str = Field(description="Service or component")
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    category: str = Field(description="e.g. OOM, Network, Auth, DB, Disk")
    message: str = Field(description="Short summary of the issue")
    raw: str = Field(description="Raw matching log line(s)")

class IncidentList(BaseModel):
    incidents: List[Incident]

def classify_logs(logs: str) -> List[dict]:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    structured = llm.with_structured_output(IncidentList)

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a senior SRE log analyst. Parse the given ops logs, "
         "extract distinct incidents, classify severity and category. "
         "Ignore INFO/DEBUG noise. Group related lines into a single incident."),
        ("human", "Logs:\n```\n{logs}\n```")
    ])
    result = structured.invoke(prompt.format_messages(logs=logs[:15000]))
    return [i.model_dump() for i in result.incidents]