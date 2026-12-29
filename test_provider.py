from app.services.provider import MockProvider

provider = MockProvider()

response = provider.generate("What is FastAPI?")

print(response)