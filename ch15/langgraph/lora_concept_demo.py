"""
LoRA concept demo (math-only intuition, no ML framework dependency).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LoraShape:
    in_features: int
    out_features: int
    rank: int

    @property
    def base_parameters(self) -> int:
        return self.in_features * self.out_features

    @property
    def lora_parameters(self) -> int:
        return (self.in_features * self.rank) + (self.rank * self.out_features)

    @property
    def reduction_ratio(self) -> float:
        return self.lora_parameters / self.base_parameters


def print_summary(shape: LoraShape) -> None:
    print(
        f"Layer: {shape.in_features}x{shape.out_features}, rank={shape.rank}\n"
        f"Base params : {shape.base_parameters:,}\n"
        f"LoRA params : {shape.lora_parameters:,}\n"
        f"Trainable ratio: {shape.reduction_ratio:.2%}"
    )


if __name__ == "__main__":
    print("Chapter 15 LoRA concept demo")
    for config in [LoraShape(4096, 4096, 8), LoraShape(4096, 4096, 16)]:
        print()
        print_summary(config)
    print("\nOperational note: lower rank reduces trainable parameters and adaptation cost.")
