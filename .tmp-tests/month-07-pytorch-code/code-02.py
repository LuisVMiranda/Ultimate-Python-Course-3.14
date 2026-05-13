import torch


FEATURE_COUNT = 3


def build_learning_tensors() -> tuple[torch.Tensor, torch.Tensor]:
    features = torch.tensor(
        [
            [80.0, 120.0, 1.0],
            [240.0, 14.0, 6.0],
            [35.0, 460.0, 0.0],
            [120.0, 90.0, 4.0],
            [70.0, 300.0, 1.0],
            [180.0, 20.0, 5.0],
            [55.0, 800.0, 0.0],
            [145.0, 45.0, 3.0],
        ],
        dtype=torch.float32,
    )
    labels = torch.tensor(
        [[0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0]],
        dtype=torch.float32,
    )
    return features, labels


def validate_tensors(features: torch.Tensor, labels: torch.Tensor) -> None:
    if features.ndim != 2:
        raise ValueError("features must be a 2D tensor shaped as rows and columns")
    if features.shape[1] != FEATURE_COUNT:
        raise ValueError(f"expected {FEATURE_COUNT} features per row")
    if labels.shape != (features.shape[0], 1):
        raise ValueError("labels must have one target value for each feature row")
    if not torch.is_floating_point(features) or not torch.is_floating_point(labels):
        raise TypeError("features and labels must use floating point tensors")


x, y = build_learning_tensors()
validate_tensors(x, y)
print({"features_shape": tuple(x.shape), "labels_shape": tuple(y.shape)})
