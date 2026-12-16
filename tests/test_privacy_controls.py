
"""
MAC5043 Final Case Study
Phase 23: Privacy Control Unit Tests

Synthetic data only.
No PostgreSQL connection required.
Original experimental results remain unchanged.
"""

import sys
from pathlib import Path

import pytest
import torch

from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from opacus import PrivacyEngine
from opacus.optimizers import DPOptimizer
from opacus.validators import ModuleValidator
from opacus.accountants import RDPAccountant
from opacus.accountants.utils import get_noise_multiplier


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neural_network import StudentRiskMLP


DELTA = 1e-6
MAX_GRAD_NORM = 1.0


def test_model_architecture():

    torch.manual_seed(42)

    model = StudentRiskMLP(136)

    features = torch.randn(8, 136)

    logits = model(features)

    parameters = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    assert parameters == 10881
    assert logits.shape == (8,)
    assert torch.isfinite(logits).all()

    ModuleValidator.validate(
        model,
        strict=True
    )


def test_per_sample_gradient_clipping():

    parameter = nn.Parameter(
        torch.zeros(2)
    )

    optimizer = DPOptimizer(
        torch.optim.SGD(
            [parameter],
            lr=0.001
        ),
        noise_multiplier=0.0,
        max_grad_norm=MAX_GRAD_NORM,
        expected_batch_size=1,
        loss_reduction="sum",
    )

    # Original gradient norm = 5.
    parameter.grad_sample = torch.tensor([
        [3.0, 4.0]
    ])

    optimizer.clip_and_accumulate()

    clipped = parameter.summed_grad

    expected = torch.tensor([
        0.6, 0.8
    ])

    assert torch.allclose(
        clipped,
        expected,
        atol=1e-5
    )

    assert torch.linalg.vector_norm(
        clipped
    ).item() <= MAX_GRAD_NORM + 1e-6


def test_gaussian_noise_addition():

    size = 20000
    multiplier = 1.5

    parameter = nn.Parameter(
        torch.zeros(size)
    )

    generator = torch.Generator()
    generator.manual_seed(42)

    optimizer = DPOptimizer(
        torch.optim.SGD(
            [parameter],
            lr=0.001
        ),
        noise_multiplier=multiplier,
        max_grad_norm=MAX_GRAD_NORM,
        expected_batch_size=1,
        loss_reduction="sum",
        generator=generator,
        secure_mode=False,
    )

    parameter.summed_grad = torch.zeros(
        size
    )

    optimizer.add_noise()

    noise = parameter.grad

    expected_std = (
        multiplier * MAX_GRAD_NORM
    )

    assert torch.isfinite(noise).all()

    assert torch.count_nonzero(
        noise
    ).item() > 0

    assert abs(
        noise.mean().item()
    ) < 0.05

    assert noise.std().item() == pytest.approx(
        expected_std,
        rel=0.05
    )


@pytest.mark.parametrize(
    "target_epsilon",
    [1.0, 3.0, 5.0, 10.0]
)
def test_noise_calibration(target_epsilon):

    steps_per_epoch = 66
    epochs = 30
    sample_rate = 1 / steps_per_epoch

    noise_multiplier = get_noise_multiplier(
        target_epsilon=target_epsilon,
        target_delta=DELTA,
        sample_rate=sample_rate,
        epochs=epochs,
        accountant="rdp",
    )

    assert noise_multiplier > 0

    accountant = RDPAccountant()

    for _ in range(
        steps_per_epoch * epochs
    ):

        accountant.step(
            noise_multiplier=noise_multiplier,
            sample_rate=sample_rate
        )

    achieved = accountant.get_epsilon(
        delta=DELTA
    )

    assert achieved > 0
    assert achieved <= target_epsilon


def test_privacy_accounting_progression():

    accountant = RDPAccountant()

    epsilon_history = []

    for _ in range(10):

        accountant.step(
            noise_multiplier=2.0,
            sample_rate=0.01
        )

        epsilon_history.append(
            accountant.get_epsilon(
                delta=DELTA
            )
        )

    assert all(
        current >= previous
        for previous, current in zip(
            epsilon_history,
            epsilon_history[1:]
        )
    )

    assert epsilon_history[-1] > (
        epsilon_history[0]
    )


def test_private_training_integration():

    torch.manual_seed(42)

    features = torch.randn(256, 136)

    labels = torch.randint(
        0, 2, (256,)
    ).float()

    dataset = TensorDataset(
        features,
        labels
    )

    loader = DataLoader(
        dataset,
        batch_size=32,
        shuffle=True,
        num_workers=0
    )

    model = StudentRiskMLP(136)

    ModuleValidator.validate(
        model,
        strict=True
    )

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001
    )

    criterion = nn.BCEWithLogitsLoss()

    engine = PrivacyEngine(
        accountant="rdp",
        secure_mode=False
    )

    generator = torch.Generator()
    generator.manual_seed(42)

    model, optimizer, loader = (
        engine.make_private_with_epsilon(
            module=model,
            optimizer=optimizer,
            data_loader=loader,
            target_epsilon=3.0,
            target_delta=DELTA,
            epochs=2,
            max_grad_norm=MAX_GRAD_NORM,
            poisson_sampling=True,
            noise_generator=generator,
        )
    )

    assert isinstance(
        optimizer,
        DPOptimizer
    )

    assert optimizer.noise_multiplier > 0

    assert optimizer.max_grad_norm == (
        MAX_GRAD_NORM
    )

    epsilon_history = []

    model.train()

    for _ in range(2):

        for features, labels in loader:

            optimizer.zero_grad()

            logits = model(features)

            if labels.numel() == 0:
                loss = logits.sum()
            else:
                loss = criterion(
                    logits,
                    labels
                )

            assert torch.isfinite(loss)

            loss.backward()
            optimizer.step()

        epsilon_history.append(
            engine.get_epsilon(DELTA)
        )

    assert epsilon_history[0] > 0

    assert epsilon_history[1] >= (
        epsilon_history[0]
    )

    assert epsilon_history[-1] <= 3.0

    assert all(
        torch.isfinite(p).all()
        for p in model.parameters()
    )
