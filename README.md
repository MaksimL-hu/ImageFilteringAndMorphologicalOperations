# Лабораторная работа №3 (Вариант №9)
## Фильтрация изображений и морфологические операции

### Описание

Проект на **Python**, реализующий **ранговую фильтрацию** изображений с маской **прямой крест 3×3** и **рангом 4/5**.

Для каждого входного изображения выполняются две ветки обработки:

1. **Полутоновая ветка**
   - перевод полноцветного изображения в полутоновое;
   - ранговая фильтрация полутонового изображения;
   - построение разностного изображения как **модуля разности** `|I - F|`;
   - дополнительное усиление разности умножением на `10`, так как без этого она визуально почти чёрная.

2. **Монохромная ветка**
   - перевод полутонового изображения в монохромное;
   - ранговая фильтрация монохромного изображения;
   - построение разностного изображения как **XOR** между исходным и отфильтрованным монохромным изображением.

Используется **ранговый фильтр** с маской **прямой крест 3×3**:

```text
0 1 0
1 1 1
0 1 0
```

---

# Исходные изображения

В качестве исходных изображений используются полноцветные изображения, получаемые через API сайта `https://www.slavcorpora.ru`.

```bash
image_urls = fetch_sample_image_urls(ORIGIN, SAMPLE_ID, limit=LIMIT)
```

Количество скачиваемых изображени (LIMIT) можно поменять в НАСТРОЙКАХ (LIMIT = None - нет лимита)

```bash
LIMIT = 3
```

| Исходное изображение 1 | Исходное изображение 2 | Исходное изображение 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/input_png/img_001.png) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/input_png/img_002.png) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/input_png/img_003.png) |

---

# Приведение изображения к полутону

Полутоновое изображение строится вручную по формуле взвешенного усреднения каналов:

```text
Y = 0.299R + 0.587G + 0.114B
```

| Полутоновое изображение 1 | Полутоновое изображение 2 | Полутоновое изображение 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/grayscale/img_001_gray.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/grayscale/img_002_gray.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/grayscale/img_003_gray.bmp) |

---
# Перевод полутонового изображения в монохромное

Используется пороговая обработка:

- gray >= 128 → 255
- gray < 128 → 0

| Монохромное изображение 1 | Монохромное изображение 2 | Монохромное изображение 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/monochrome/img_001_mono.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/monochrome/img_002_mono.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/monochrome/img_003_mono.bmp) |

---

# Ранговая фильтрация

Для каждого полутонового изображения применяется ранговый фильтр с маской **прямой крест 3×3** и рангом **4/5**.  
Для полутонового изображения выбирается **4-й по возрастанию элемент из 5 значений маски**.

| Отфильтрованное полутоновое 1 | Отфильтрованное полутоновое 2 | Отфильтрованное полутоновое 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/filtered_gray/img_001_rank4of5_cross_gray.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/filtered_gray/img_002_rank4of5_cross_gray.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/filtered_gray/img_003_rank4of5_cross_gray.bmp) |

Для каждого изображения полутоновое изображение сначала переводится в монохромное, после чего к нему применяется бинарный ранговый фильтр с той же маской **прямой крест 3×3** и рангом **4/5**.  
В этом случае выходной пиксель становится белым, если среди 5 элементов маски не меньше 4 белых пикселей, иначе — чёрным.

| Отфильтрованное монохромное 1 | Отфильтрованное монохромное 2 | Отфильтрованное монохромное 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/filtered_mono/img_001_rank4of5_cross_mono.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/filtered_mono/img_002_rank4of5_cross_mono.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/filtered_mono/img_003_rank4of5_cross_mono.bmp) |

---

# Разностные изображения

Для полутоновых изображений разностное изображение вычисляется как **модуль разности** между исходным и отфильтрованным изображением:

```text
|I - F|
```

| Разность полутонового 1 | Разность полутонового 2 | Разность полутонового 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_gray/img_001_abs_difference.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_gray/img_002_abs_difference.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_gray/img_003_abs_difference.bmp) |

Так как полученное разностное полутоновое изображение оказалось визуально слишком тёмным, дополнительно была выполнена контрастировка умножением на 10.

| Разность полутонового 1 | Разность полутонового 2 | Разность полутонового 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_gray/img_001_abs_difference_x10.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_gray/img_002_abs_difference_x10.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_gray/img_003_abs_difference_x10.bmp) |

Для монохромных изображений разностное изображение вычисляется с помощью операции XOR между исходным и отфильтрованным монохромным изображением.

| XOR монохромного 1 | XOR монохромного 2 | XOR монохромного 3 |
|---|---|---|
| ![Input 1](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_mono/img_001_xor_difference.bmp) | ![Input 2](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_mono/img_002_xor_difference.bmp) | ![Input 3](./ImageFilteringAndMorphologicalOperations/lab3_output/difference_mono/img_003_xor_difference.bmp) |

---

# Установка

Установка зависимостей:

```bash
pip install requests numpy pillow matplotlib
```

---
# Запуск программы

Запуск программы:

```bash
python main.py
```