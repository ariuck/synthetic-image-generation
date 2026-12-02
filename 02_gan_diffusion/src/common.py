from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
AUG_VAE_ROOT = PROJECT_ROOT / "01_augmentation_vae"

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
}


def rel(path: Path) -> str:
    """Path relative to the project root, for portable CSV records."""
    try:
        return Path(path).resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


def list_images(directory: Path) -> list[Path]:
    if not directory.exists():
        return []

    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file()
        and path.suffix.lower() in VALID_EXTENSIONS
    )


def augmented_split_train_dir(dataset: str) -> Path:
    if dataset not in {"apple", "banana"}:
        raise ValueError(
            f"지원하지 않는 dataset: {dataset}"
        )

    return (
        AUG_VAE_ROOT
        / "data"
        / dataset
        / "split"
        / "train"
    )


def get_paths(dataset: str) -> dict[str, Path]:
    result_root = ROOT / "results" / dataset
    model_root = ROOT / "models" / dataset
    report_root = ROOT / "reports" / dataset

    paths = {
        "train": augmented_split_train_dir(dataset),
        "dcgan_epochs": result_root / "dcgan" / "epochs",
        "dcgan_final": result_root / "dcgan" / "final",
        "wgan_epochs": result_root / "wgan_gp" / "epochs",
        "wgan_final": result_root / "wgan_gp" / "final",
        "diffusion": result_root / "diffusion",
        "compare": result_root / "compare",
        "model": model_root,
        "report": report_root,
    }

    for key, path in paths.items():
        if key == "train":
            continue

        path.mkdir(parents=True, exist_ok=True)

    return paths
