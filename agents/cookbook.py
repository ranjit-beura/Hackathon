from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

def build_cookbook(incidents: list, remediations: list) -> str:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You produce an actionable incident-response checklist in Markdown. "
         "Use sections: Immediate Actions, Diagnostics, Fixes, Verification, Prevention."),
        ("human", "Incidents:\n{incidents}\n\nRemediations:\n{remediations}")
    ])
    return llm.invoke(prompt.format_messages(
        incidents=incidents, remediations=remediations
    )).content