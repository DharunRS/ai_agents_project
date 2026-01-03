from langchain_community.llms import HuggingFaceHub

llm = HuggingFaceHub(
    repo_id="meta-llama/Llama-2-7b-chat-hf",
    model_kwargs={"temperature": 0}
)

response = llm.invoke("Hello LangChain, are you working?")
print(response)

