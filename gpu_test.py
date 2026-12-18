import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"GPU name: {torch.cuda.get_device_name(0)}")
    x = torch.randn(1000, 1000, device="cuda")
    y = (x @ x).sum()
    print(f"GPU computation result: {y.item():.2f}")
else:
    print("GPU not available - do not proceed until you fix this")
