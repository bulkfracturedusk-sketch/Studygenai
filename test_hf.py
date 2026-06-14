from huggingface_hub import whoami

# Never store real tokens in source control.
# Use environment variables or a local secrets manager instead.
# token = os.getenv("HF_TOKEN")

token = "your_hf_token_here"

print(whoami(token))