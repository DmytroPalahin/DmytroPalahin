<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/hero/ru-dark-narrow.svg">
  <source media="(max-width: 640px)" srcset="assets/hero/ru-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/ru-dark.svg">
  <img src="assets/hero/ru-light.svg" width="100%" alt="Data Engineer и MLOps в Париже. Дата-пайплайны, инструменты для разработчиков и ML-системы. Три года в Société Générale Assurances; диплом инженера Sup Galilée, 2026.">
</picture>

<p align="center"><sub><a href="README.md">English</a> · <a href="README.fr.md">Français</a> · <b>Русский</b> · <a href="README.ua.md">Українська</a></sub></p>

Мне важно, чтобы системы были протестированы, воспроизводимы и задокументированы: репозитории ниже сделаны именно так. Моя база — прикладная математика, теория вероятностей, статистика и оптимизация; интересуюсь количественными исследованиями, системным трейдингом и рыночными данными. Работаю на русском, французском, английском и украинском.

## Проекты

### Data engineering и машинное обучение

- **[phishing-email-detection-system](https://github.com/DmytroPalahin/phishing-email-detection-system)** — PhishGuard: объяснимое обнаружение фишинговых писем, рассчитанное на продакшн. Разбирает сырой MIME, HTML и голосовые сообщения, оценивает каждое письмо калиброванным ансамблем TF-IDF и LightGBM и объясняет каждый вердикт.<br><sub>Python · scikit-learn · LightGBM · Whisper · FastAPI · Docker · Kubernetes</sub>
- **[fx-rates-airflow](https://github.com/DmytroPalahin/fx-rates-airflow)** — Ежедневные курсы валют ЕЦБ и Национального банка Украины под управлением Apache Airflow 3: сырой слой в S3, хранилище на Postgres, проверки качества данных и оповещения об аномалиях.<br><sub>Python · Apache Airflow 3 · PostgreSQL · S3 · Docker Compose</sub>

### Инструменты и документация как код

- **[git-cheat-sheet](https://github.com/DmytroPalahin/git-cheat-sheet)** — Современный справочник по Git, от первого коммита до переписывания истории, на четырёх языках. Из одного исходника в Markdown собираются сайт и PDF для печати.<br><sub>Markdown · Python · GitHub Actions · GitHub Pages</sub>
- **[cv-latex](https://github.com/DmytroPalahin/cv-latex)** — Моё резюме в LaTeX на английском и французском, которое собирает и проверяет GitHub Actions: одна страница, извлечение текста проверяется шестью PDF-парсерами, ссылки тестируются каждую неделю.<br><sub>LaTeX · Python · GitHub Actions</sub>
- **[apprenticeship-report](https://github.com/DmytroPalahin/apprenticeship-report)** — Отчёт об альтернансе 2023–2026 на французском и английском: 19 миссий в data engineering и MLOps в Société Générale Assurances. Одна структура, два издания, схемы в виде кода.<br><sub>LuaLaTeX · KOMA-Script · TikZ · Python · GitHub Actions</sub>

### Алгоритмы и системное программирование

- **[aco-tsp](https://github.com/DmytroPalahin/aco-tsp)** — Муравьиный алгоритм для задачи коммивояжёра: протестированная библиотека на C11 и утилита командной строки.<br><sub>C11 · CMake</sub>
- **[battleship](https://github.com/DmytroPalahin/battleship)** — «Морской бой» на C11 и GTK 3: архитектура MVC, игровой движок без зависимостей и три уровня ИИ, сила которых измерена.<br><sub>C11 · GTK 3 · CMake · sanitizers</sub>
- **[cellular-automata](https://github.com/DmytroPalahin/cellular-automata)** — Cellula: движок клеточных автоматов для решёток любой размерности с языком правил, описаниями в XML и просмотрщиком на Swing.<br><sub>Java 21 · Maven · Swing</sub>
- **[leet-code](https://github.com/DmytroPalahin/leet-code)** — Решения LeetCode на Python, разложенные по темам: один файл на задачу, с условием, решением и юнит-тестами.<br><sub>Python · pytest · Ruff · uv</sub>

### Рынки

- **[sessions-indicator](https://github.com/DmytroPalahin/sessions-indicator)** — Индикатор TradingView для торговых сессий: killzones ICT, максимумы и минимумы сессии и предыдущего дня, opening range, initial balance и панель, с автоматическим учётом перехода на летнее время.<br><sub>Pine Script v6 · Python</sub>

### Другие репозитории

- [uvkit](https://github.com/DmytroPalahin/uvkit) — генерация Python-проектов с uv, Ruff и pytest, в подготовке
- [logistics-center-placement](https://github.com/DmytroPalahin/logistics-center-placement) — размещение логистических центров: модель MILP в CPLEX, жадные эвристики и стохастический спуск
- [hsReact](https://github.com/DmytroPalahin/hsReact) — реакционные системы и процессы на Haskell
- [Anomaly_Detection](https://github.com/DmytroPalahin/Anomaly_Detection) — поиск аномалий методом частичной разметки данных, на Python
- [Reconnaisseur_de_Langue](https://github.com/DmytroPalahin/Reconnaisseur_de_Langue) — перцептрон для определения языка, написанный с нуля на C
- [Filtering_Images](https://github.com/DmytroPalahin/Filtering_Images) — фильтрация импульсного шума на видеоизображениях: статья 2021 года и демо-страницы
- [nosql-notes](https://github.com/DmytroPalahin/nosql-notes) — заметки и упражнения по NoSQL-базам: Redis, MongoDB
- [Atlas](https://github.com/DmytroPalahin/Atlas) — веб-приложение для поиска фильмов на Next.js и TypeScript, командный проект
- [web-petits-trains](https://github.com/DmytroPalahin/web-petits-trains) — симулятор поездов в браузере, на JavaScript
- [portfolio-classic](https://github.com/DmytroPalahin/portfolio-classic) — многоязычный сайт-портфолио на PHP и XSLT

## Опыт и образование

**Data Engineer / MLOps, альтернанс** · Société Générale Assurances, La Défense · 09/2023 – 08/2026

- **Автоматическая миграция SAS → Python** на базе GitHub Copilot: prompt engineering, переиспользуемые Skills и постоянный контекст, с двухуровневым набором тестов.<br><sub>Python · Polars · DuckDB · AWS S3</sub>
- **Пайплайн переноса 500+ ГБ SAS-датасетов в AWS S3**: спроектировал и автоматизировал его и открыл данные дата-командам.<br><sub>Python · fsspec · smbfs · Bash</sub>
- **3 расширения для VS Code** для внутренней Data-платформы, которой пользуются 30+ дата-сайентистов и аналитиков; поддерживал 35+ расширений и `code-server` для 40+ пользователей.<br><sub>TypeScript · Python · Linux</sub>
- **Дашборд мониторинга с 10+ операционными KPI** для колл-бота Zaion и анализ года продакшн-данных, который выявил основные причины ошибок и дал 3 рекомендации.<br><sub>Apache Superset · PostgreSQL · pandas</sub>

**Образование** — Диплом инженера по информатике, Sup Galilée, 2023–2026 · Подготовительная программа инженерной школы, Université Sorbonne Paris Nord, 2021–2023

**Публикация** — Метод фильтрации импульсного шума на видеоизображениях, *Informatics and Mathematical Methods in Simulation*, т. 11 (2021), № 4 ([репозиторий](https://github.com/DmytroPalahin/Filtering_Images))

## Стек

| Область | Технологии |
| --- | --- |
| Языки | Python · SQL · C · C++ · TypeScript · JavaScript · Java · Julia · Haskell · Bash · MATLAB · LaTeX · Pine Script |
| Data engineering | Apache Spark · PySpark · Apache Airflow · dbt · Kafka · Polars · DuckDB · pandas · NumPy · PostgreSQL · MySQL · BigQuery · Oracle · AWS S3 |
| Машинное обучение | scikit-learn · LightGBM · XGBoost · TensorFlow · Keras · MLflow |
| Платформа и доставка | AWS · Docker · Kubernetes · FastAPI · Linux · GitHub Actions · Jenkins |
| Качество и инструменты | uv · Ruff · ty · pytest · pre-commit · zizmor · Make · CMake · Git · GitHub Copilot |
| Анализ и визуализация | Apache Superset · Plotly · Matplotlib · seaborn · Jupyter |

## Как я работаю

Мои недавние репозитории сделаны по одному стандарту; целиком он виден в git-cheat-sheet:

- **Защищённая `main`.** Изменение приходит через pull request с подписанными коммитами и одной обязательной проверкой; правила [хранятся в репозитории](https://github.com/DmytroPalahin/git-cheat-sheet/tree/main/.github/rulesets) и [покрыты тестами](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/tests/test_rulesets.py).
- **Цепочка поставок.** Каждый GitHub Action закреплён по хэшу коммита, токены workflow по умолчанию только на чтение, [zizmor и actionlint](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.pre-commit-config.yaml) проверяют сами workflow, а у релиза есть [аттестация происхождения сборки](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/SECURITY.md#verifying-a-release).
- **Воспроизводимые окружения.** uv с закоммиченным lock-файлом и [CI, который падает](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.github/workflows/ci.yml), если lock-файл устарел.
- **Проверки до ревью.** Ruff, ty и pytest запускаются как [pre-commit-хуки](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.pre-commit-config.yaml) и повторно в CI, за одной обязательной проверкой.
- **Решения записаны.** [Документ об архитектуре](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/docs/ARCHITECTURE.md), [changelog](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/CHANGELOG.md) и Conventional Commits.

## Контакты

[Почта](mailto:dmytro.palahin@gmail.com) · [LinkedIn](https://www.linkedin.com/in/dmytro-palahin/) · [Telegram](https://t.me/dmitry_plhn) · [Резюме (PDF)](https://github.com/DmytroPalahin/cv-latex/raw/main/src/en/cv-dmytro-palahin-en.pdf)
