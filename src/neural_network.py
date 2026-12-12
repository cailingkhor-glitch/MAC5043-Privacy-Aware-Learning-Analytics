
"""
MAC5043 Final Case Study
Shared neural network architecture.

Used for:
- Non-private neural network (E04-E06)
- Differential privacy (E07-E18)
- Federated learning (E19-E21)
"""

import torch
from torch import nn


class StudentRiskMLP(nn.Module):

    def __init__(self, input_dim):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),

            nn.Linear(64, 32),
            nn.ReLU(),

            nn.Linear(32, 1)
        )

    def forward(self, x):
        return self.network(x).squeeze(-1)


if __name__ == "__main__":

    torch.manual_seed(42)

    # Synthetic data for architecture verification only
    input_dim = 20
    model = StudentRiskMLP(input_dim)

    sample = torch.randn(8, input_dim)

    logits = model(sample)
    probabilities = torch.sigmoid(logits)

    print("MAC5043 SHARED NEURAL NETWORK")
    print("=" * 50)

    print(model)

    print("\nInput shape:", sample.shape)
    print("Output shape:", logits.shape)
    print("Probability shape:", probabilities.shape)

    parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    print("Trainable parameters:", parameters)

    assert logits.shape == (8,)
    assert torch.isfinite(logits).all()
    assert ((probabilities >= 0) &
            (probabilities <= 1)).all()

    print("\nArchitecture verification passed.")
