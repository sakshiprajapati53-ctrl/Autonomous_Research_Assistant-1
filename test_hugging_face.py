from service.llm import huggingface_llm
response = huggingface_llm.invoke(
    "Explain generative AI in space technology in 5 bullet points."
)
print(response.content)
