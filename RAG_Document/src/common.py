"""Shared RAG chain pieces: prompt, context formatting, chain builder."""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Answer using ONLY the context below. If the context is insufficient, say "
            "\"I don't know based on the provided documents.\" "
            "Cite the sources you used like [1], [2].",
        ),
        ("human", "Context:\n{context}\n\nQuestion: {question}"),
    ]
)


def format_docs(docs) -> str:
    return "\n\n".join(
        f"[{i + 1}] (source={d.metadata.get('source')}, "
        f"section={d.metadata.get('h2') or d.metadata.get('page')})\n{d.page_content}"
        for i, d in enumerate(docs)
    )


def make_chain(retriever, llm):
    """retriever can be any LangChain Retriever or Runnable that maps str -> list[Document]."""
    return (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | PROMPT
        | llm
        | StrOutputParser()
    )
