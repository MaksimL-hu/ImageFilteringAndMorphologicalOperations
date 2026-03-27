from pathlib import Path
from io import BytesIO
import requests
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# -----------------------------
# НАСТРОЙКИ
# -----------------------------
ORIGIN = "https://www.slavcorpora.ru"
SAMPLE_ID = "b008ae91-32cf-4d7d-84e4-996144e4edb7"
LIMIT = 3

OUTPUT_DIR = Path("lab3_output")
INPUT_DIR = OUTPUT_DIR / "input_png"
GRAY_DIR = OUTPUT_DIR / "grayscale"
MONO_DIR = OUTPUT_DIR / "monochrome"
FILTERED_GRAY_DIR = OUTPUT_DIR / "filtered_gray"
FILTERED_MONO_DIR = OUTPUT_DIR / "filtered_mono"
DIFF_GRAY_DIR = OUTPUT_DIR / "difference_gray"
DIFF_MONO_DIR = OUTPUT_DIR / "difference_mono"

WINDOW_SIZE = 3
RANK = 4                 # ранг 4/5
BINARY_THRESHOLD = 128   # порог для перевода полутонового изображения в монохромное
GRAY_DIFF_FACTOR = 10    # усиление модуля разности для полутонового изображения

for folder in [
    OUTPUT_DIR,
    INPUT_DIR,
    GRAY_DIR,
    MONO_DIR,
    FILTERED_GRAY_DIR,
    FILTERED_MONO_DIR,
    DIFF_GRAY_DIR,
    DIFF_MONO_DIR,
]:
    folder.mkdir(parents=True, exist_ok=True)


# -----------------------------
# ЗАГРУЗКА ИЗОБРАЖЕНИЙ ИЗ API
# -----------------------------
def fetch_sample_image_urls(origin: str, sample_id: str, limit: int | None = None) -> list[str]:
    response = requests.get(f"{origin}/api/samples/{sample_id}", timeout=30)
    response.raise_for_status()
    sample_data = response.json()

    image_urls = [f"{origin}/images/{page['filename']}" for page in sample_data["pages"]]

    if limit is not None:
        image_urls = image_urls[:limit]

    return image_urls


def download_images_as_png(image_urls: list[str], out_dir: Path) -> list[Path]:
    saved_paths = []

    for idx, url in enumerate(image_urls, start=1):
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        img = Image.open(BytesIO(response.content)).convert("RGB")
        out_path = out_dir / f"img_{idx:03d}.png"
        img.save(out_path, format="PNG")
        saved_paths.append(out_path)

        print(f"[OK] Скачано: {out_path}")

    return saved_paths


# -----------------------------
# RGB -> GRAYSCALE ВРУЧНУЮ
# -----------------------------
def rgb_to_grayscale_manual(rgb: np.ndarray) -> np.ndarray:
    rgb_f = rgb.astype(np.float32)

    r = rgb_f[:, :, 0]
    g = rgb_f[:, :, 1]
    b = rgb_f[:, :, 2]

    gray = 0.299 * r + 0.587 * g + 0.114 * b
    return np.clip(gray, 0, 255).astype(np.uint8)


def load_image_as_gray_manual(path: Path) -> np.ndarray:
    img = Image.open(path).convert("RGB")
    rgb = np.array(img, dtype=np.uint8)
    return rgb_to_grayscale_manual(rgb)


# -----------------------------
# GRAYSCALE -> MONOCHROME ВРУЧНУЮ
# -----------------------------
def grayscale_to_binary_manual(gray: np.ndarray, threshold: int = 128) -> np.ndarray:
    """
    Ручной перевод полутонового изображения в монохромное.
    Если gray >= threshold -> белый (255), иначе чёрный (0).
    """
    binary = np.where(gray >= threshold, 255, 0).astype(np.uint8)
    return binary


# -----------------------------
# СОХРАНЕНИЕ
# -----------------------------
def save_gray_image(img: np.ndarray, path: Path) -> None:
    Image.fromarray(img, mode="L").save(path)


# -----------------------------
# МАСКА "ПРЯМОЙ КРЕСТ" 3x3
#   0 1 0
#   1 1 1
#   0 1 0
# -----------------------------
def get_cross_values(padded: np.ndarray, y: int, x: int) -> list[int]:
    return [
        int(padded[y, x]),      # центр
        int(padded[y - 1, x]),  # верх
        int(padded[y + 1, x]),  # низ
        int(padded[y, x - 1]),  # лево
        int(padded[y, x + 1]),  # право
    ]


# -----------------------------
# БИНАРНЫЙ РАНГОВЫЙ ФИЛЬТР
# Ранг 4/5:
# если среди 5 пикселей креста хотя бы 4 белых, то выход = 255
# иначе 0
# -----------------------------
def rank_filter_binary_cross_3x3(img: np.ndarray, rank: int = 4) -> np.ndarray:
    if rank < 1 or rank > 5:
        raise ValueError("rank должен быть в диапазоне 1..5")

    h, w = img.shape
    padded = np.pad(img, 1, mode="edge")
    result = np.zeros((h, w), dtype=np.uint8)

    for y in range(h):
        for x in range(w):
            yy = y + 1
            xx = x + 1

            values = get_cross_values(padded, yy, xx)
            white_count = sum(1 for v in values if v > 0)

            result[y, x] = 255 if white_count >= rank else 0

    return result


# -----------------------------
# ПОЛУТОНОВЫЙ РАНГОВЫЙ ФИЛЬТР
# Ранг 4/5 = 4-й по возрастанию элемент из 5
# -----------------------------
def rank_filter_grayscale_cross_3x3(img: np.ndarray, rank: int = 4) -> np.ndarray:
    if rank < 1 or rank > 5:
        raise ValueError("rank должен быть в диапазоне 1..5")

    h, w = img.shape
    padded = np.pad(img, 1, mode="edge")
    result = np.zeros((h, w), dtype=np.uint8)

    for y in range(h):
        for x in range(w):
            yy = y + 1
            xx = x + 1

            values = get_cross_values(padded, yy, xx)
            values.sort()
            result[y, x] = values[rank - 1]

    return result


# -----------------------------
# РАЗНОСТНЫЕ ИЗОБРАЖЕНИЯ
# -----------------------------
def xor_difference(original: np.ndarray, filtered: np.ndarray) -> np.ndarray:
    orig_bool = original > 0
    filt_bool = filtered > 0
    diff_bool = np.logical_xor(orig_bool, filt_bool)
    return (diff_bool.astype(np.uint8) * 255)


def abs_difference(original: np.ndarray, filtered: np.ndarray) -> np.ndarray:
    diff = np.abs(original.astype(np.int16) - filtered.astype(np.int16))
    return np.clip(diff, 0, 255).astype(np.uint8)


def enhance_difference(diff: np.ndarray, factor: int = 10) -> np.ndarray:
    enhanced = diff.astype(np.int16) * factor
    return np.clip(enhanced, 0, 255).astype(np.uint8)


# -----------------------------
# ОБРАБОТКА ОДНОГО ИЗОБРАЖЕНИЯ
# -----------------------------
def process_one_image(path: Path) -> None:
    stem = path.stem

    # 1. Полутон
    gray = load_image_as_gray_manual(path)
    gray_path = GRAY_DIR / f"{stem}_gray.bmp"
    save_gray_image(gray, gray_path)

    # 2. Монохром из полутона
    mono = grayscale_to_binary_manual(gray, threshold=BINARY_THRESHOLD)
    mono_path = MONO_DIR / f"{stem}_mono.bmp"
    save_gray_image(mono, mono_path)

    # -------------------------
    # ВЕТКА 1: ПОЛУТОНОВОЕ
    # -------------------------
    filtered_gray = rank_filter_grayscale_cross_3x3(gray, rank=RANK)
    diff_gray = abs_difference(gray, filtered_gray)
    diff_gray_x10 = enhance_difference(diff_gray, factor=GRAY_DIFF_FACTOR)

    filtered_gray_path = FILTERED_GRAY_DIR / f"{stem}_rank4of5_cross_gray.bmp"
    diff_gray_path = DIFF_GRAY_DIR / f"{stem}_abs_difference.bmp"
    diff_gray_x10_path = DIFF_GRAY_DIR / f"{stem}_abs_difference_x10.bmp"

    save_gray_image(filtered_gray, filtered_gray_path)
    save_gray_image(diff_gray, diff_gray_path)
    save_gray_image(diff_gray_x10, diff_gray_x10_path)

    # -------------------------
    # ВЕТКА 2: МОНОХРОМНОЕ
    # -------------------------
    filtered_mono = rank_filter_binary_cross_3x3(mono, rank=RANK)
    diff_mono = xor_difference(mono, filtered_mono)

    filtered_mono_path = FILTERED_MONO_DIR / f"{stem}_rank4of5_cross_mono.bmp"
    diff_mono_path = DIFF_MONO_DIR / f"{stem}_xor_difference.bmp"

    save_gray_image(filtered_mono, filtered_mono_path)
    save_gray_image(diff_mono, diff_mono_path)

    print(f"[OK] Обработано: {path.name}")
    print(f"     gray:              {gray_path}")
    print(f"     mono:              {mono_path}")
    print(f"     filtered gray:     {filtered_gray_path}")
    print(f"     diff gray:         {diff_gray_path}")
    print(f"     diff gray x10:     {diff_gray_x10_path}")
    print(f"     filtered mono:     {filtered_mono_path}")
    print(f"     xor mono:          {diff_mono_path}")


# -----------------------------
# MAIN
# -----------------------------
def main():
    print("=== Лабораторная работа №3 ===")
    print("Метод: ранговый фильтр")
    print("Маска: прямой крест 3x3")
    print("Ранг: 4/5")
    print()

    print("Загрузка изображений из API...")
    image_urls = fetch_sample_image_urls(ORIGIN, SAMPLE_ID, limit=LIMIT)
    print(f"Найдено изображений: {len(image_urls)}")

    input_paths = download_images_as_png(image_urls, INPUT_DIR)

    print("\nЗапуск обработки...")
    for path in input_paths:
        process_one_image(path)

    print("\nГотово.")
    print(f"Результаты сохранены в: {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()