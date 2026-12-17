# Розпізнавання облич на Flask

Додаткова лабораторна робота № 7, ПЗ‑11–13. Додаток приймає еталонне фото з міткою, обчислює 128-вимірний вектор обличчя та зберігає його в локальній базі FaceDB. Друга форма перевіряє новий знімок і показує знайдену мітку або повідомлення про невідоме обличчя.

## Як виглядає перевірка

![Результат розпізнавання на іншому знімку](screenshots/recognized.jpg)

| Сценарій | Результат |
| --- | --- |
| Запуск із порожньою базою | [Початковий екран](screenshots/start.jpg) |
| Реєстрація еталонного фото | [Додавання зразка](screenshots/enrolled.jpg) |
| Перевірка іншого фото відомої особи | [Розпізнавання](screenshots/recognized.jpg) |
| Перевірка особи, якої немає в базі | [Невідоме обличчя](screenshots/unknown.jpg) |

## Запуск на Windows

Команди з папки проєкту. Використайте Conda або Micromamba.

| Conda | Micromamba |
| --- | --- |
| `conda env create -f environment.yml` | `micromamba create -f environment.yml -y` |
| `conda run -n face-lab python app.py` | `micromamba run -n face-lab python app.py` |

Відкрийте [127.0.0.1:5000](http://127.0.0.1:5000/). Щоб зупинити сервер, натисніть Ctrl+C у терміналі.

## Демонстрація

1. У лівій формі введіть `Joe Biden`, виберіть `demo/joe_biden.jpeg` і додайте зразок.
2. У правій формі виберіть `demo/joe_biden_2.jpeg` і натисніть «Розпізнати обличчя».
3. Повторіть перевірку з `demo/narendra_modi.jpeg`. Очікувана відповідь — «Невідоме обличчя».

Автоматична перевірка на чистій базі:

```powershell
conda run -n face-lab python -X utf8 evaluate.py
```

Перевірено два нові фото відомих осіб, два фото невідомих осіб і файл без обличчя. Збіглися всі п’ять очікуваних результатів. [Збережені результати](results/demo-results.json)

## Код

- [app.py](app.py) — маршрути Flask, валідація зображення та пошук збігу.
- [templates/index.html](templates/index.html) і [static/app.js](static/app.js) — форми, попередній перегляд та асинхронні запити.
- [evaluate.py](evaluate.py) — запуск контрольних сценаріїв і підрахунок результатів.

Додаток працює на `127.0.0.1`. Робоча база `facedata/` створюється локально. Оцінка FaceDB показує схожість у межах використаної конфігурації.

## Джерела

- [МДУ. Матеріали ПЗ‑11–13 і демонстраційні знімки](https://drive.google.com/drive/folders/12FW-YwTzbSiqoV57JJ9Gg-6RNuhBUkkZ)
- [FaceDB](https://github.com/datat/facedb)
- [Приклади face_recognition](https://github.com/ageitgey/face_recognition/tree/master/examples) — `obama2.jpg`, `alex-lacamoire.png`
