from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel
from typing import List

class Remediation(BaseModel):
    incident_index: int
    root_cause: str
    fix_steps: List[str]
    rationale: str

class RemediationList(BaseModel):
    remediations: List[Remediation]

def map_remediations(incidents: list) -> list:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    structured = llm.with_structured_output(RemediationList)
    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are an SRE remediation expert. For each incident, give probable "
         "root cause, concrete fix steps (CLI/code where useful), and short rationale."),
        ("human", "Incidents JSON:\n{incidents}")
    ])
    result = structured.invoke(prompt.format_messages(incidents=incidents))
    return [r.model_dump() for r in result.remediations]