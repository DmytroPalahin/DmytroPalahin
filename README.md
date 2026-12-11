<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/hero/en-dark-narrow.svg">
  <source media="(max-width: 640px)" srcset="assets/hero/en-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/en-dark.svg">
  <img src="assets/hero/en-light.svg" width="100%" alt="Data Engineer and MLOps in Paris. Data pipelines, developer tooling and ML systems. Three years at Société Générale Assurances; engineering degree from Sup Galilée, 2026.">
</picture>

<p align="center"><sub><b>English</b> · <a href="README.fr.md">Français</a> · <a href="README.ru.md">Русский</a> · <a href="README.ua.md">Українська</a></sub></p>

I care about systems that are tested, reproducible and documented: the repositories below are built that way. My background is in applied mathematics, probability, statistics and optimisation, and I am interested in quantitative research, systematic trading and market data. I work in English, French, Ukrainian and Russian.

## Projects

### Data engineering and machine learning

- **[phishing-email-detection-system](https://github.com/DmytroPalahin/phishing-email-detection-system)** — PhishGuard: explainable phishing email detection built for production. It parses raw MIME, HTML and voicemail, scores each message with a calibrated TF-IDF and LightGBM ensemble, and explains every verdict.<br><sub>Python · scikit-learn · LightGBM · Whisper · FastAPI · Docker · Kubernetes</sub>
- **[fx-rates-airflow](https://github.com/DmytroPalahin/fx-rates-airflow)** — Daily FX rates from the ECB and the National Bank of Ukraine, orchestrated with Apache Airflow 3: an S3 raw layer, a Postgres warehouse, data quality checks and anomaly alerts.<br><sub>Python · Apache Airflow 3 · PostgreSQL · S3 · Docker Compose</sub>

### Tooling and documentation as code

- **[git-cheat-sheet](https://github.com/DmytroPalahin/git-cheat-sheet)** — A modern Git reference, from the first commit to history surgery, in four languages. One Markdown source builds the website and the print-ready PDFs.<br><sub>Markdown · Python · GitHub Actions · GitHub Pages</sub>
- **[cv-latex](https://github.com/DmytroPalahin/cv-latex)** — My CV in LaTeX, in English and French, built and checked by GitHub Actions: one page, text extraction verified with six PDF parsers, links tested every week.<br><sub>LaTeX · Python · GitHub Actions</sub>
- **[apprenticeship-report](https://github.com/DmytroPalahin/apprenticeship-report)** — Apprenticeship report 2023–2026 in French and English: 19 missions in data engineering and MLOps at Société Générale Assurances. One structure, two editions, diagrams as code.<br><sub>LuaLaTeX · KOMA-Script · TikZ · Python · GitHub Actions</sub>

### Algorithms and systems programming

- **[aco-tsp](https://github.com/DmytroPalahin/aco-tsp)** — Ant colony optimisation for the travelling salesman problem: a tested C11 library and a command-line tool.<br><sub>C11 · CMake</sub>
- **[battleship](https://github.com/DmytroPalahin/battleship)** — Battleship in C11 and GTK 3: MVC architecture, a dependency-free game engine and three AI levels whose strength is measured.<br><sub>C11 · GTK 3 · CMake · sanitizers</sub>
- **[cellular-automata](https://github.com/DmytroPalahin/cellular-automata)** — Cellula: a cellular automaton engine for grids of any dimension, with a rule language, XML definitions and a Swing viewer.<br><sub>Java 21 · Maven · Swing</sub>
- **[leet-code](https://github.com/DmytroPalahin/leet-code)** — LeetCode solutions in Python, organised by topic: one file per problem, with the statement, the solution and its unit tests.<br><sub>Python · pytest · Ruff · uv</sub>

### Markets

- **[sessions-indicator](https://github.com/DmytroPalahin/sessions-indicator)** — A TradingView indicator for trading sessions: ICT killzones, session and previous-day highs and lows, opening range, initial balance and a dashboard, with automatic DST.<br><sub>Pine Script v6 · Python</sub>

### More repositories

- [uvkit](https://github.com/DmytroPalahin/uvkit) — scaffolding for Python projects with uv, Ruff and pytest, in preparation
- [logistics-center-placement](https://github.com/DmytroPalahin/logistics-center-placement) — facility location as a MILP solved with CPLEX, with greedy heuristics and stochastic descent
- [hsReact](https://github.com/DmytroPalahin/hsReact) — reaction systems and processes modelled in Haskell
- [Anomaly_Detection](https://github.com/DmytroPalahin/Anomaly_Detection) — anomaly detection with partial data labelling, in Python
- [Reconnaisseur_de_Langue](https://github.com/DmytroPalahin/Reconnaisseur_de_Langue) — a perceptron for language identification, written from scratch in C
- [Filtering_Images](https://github.com/DmytroPalahin/Filtering_Images) — impulse-noise filtering for video images: the 2021 paper and its demo pages
- [nosql-notes](https://github.com/DmytroPalahin/nosql-notes) — notes and exercises on NoSQL databases: Redis, MongoDB
- [Atlas](https://github.com/DmytroPalahin/Atlas) — a film discovery web app in Next.js and TypeScript, team project
- [web-petits-trains](https://github.com/DmytroPalahin/web-petits-trains) — a train simulator in the browser, in JavaScript
- [portfolio-classic](https://github.com/DmytroPalahin/portfolio-classic) — a multilingual portfolio website in PHP and XSLT

## Experience and education

**Data Engineer / MLOps, work-study** · Société Générale Assurances, La Défense · 09/2023 – 08/2026

- **Automated SAS → Python migration** built on GitHub Copilot: prompt engineering, reusable Skills and persistent context, validated by a two-tier test suite.<br><sub>Python · Polars · DuckDB · AWS S3</sub>
- **Migration pipeline moving 500+ GB of SAS datasets to AWS S3**, designed and automated, which opened them to the data teams.<br><sub>Python · fsspec · smbfs · Bash</sub>
- **3 VS Code extensions** built and shipped for the internal data platform used by 30+ data scientists and analysts; maintained 35+ extensions and `code-server` for 40+ users.<br><sub>TypeScript · Python · Linux</sub>
- **Monitoring dashboard tracking 10+ operational KPIs** for the Zaion callbot, and an analysis of one year of production data that identified the main error causes and led to 3 recommendations.<br><sub>Apache Superset · PostgreSQL · pandas</sub>

**Education** — Engineering degree in Computer Science, Sup Galilée, 2023–2026 · Preparatory programme for engineering studies, Université Sorbonne Paris Nord, 2021–2023

**Publication** — Impulse noise filtering method for video images, *Informatics and Mathematical Methods in Simulation*, Vol. 11 (2021), No. 4 ([repository](https://github.com/DmytroPalahin/Filtering_Images))

## Stack

| Area | Technologies |
| --- | --- |
| Languages | Python · SQL · C · C++ · TypeScript · JavaScript · Java · Julia · Haskell · Bash · MATLAB · LaTeX · Pine Script |
| Data engineering | Apache Spark · PySpark · Apache Airflow · dbt · Kafka · Polars · DuckDB · pandas · NumPy · PostgreSQL · MySQL · BigQuery · Oracle · AWS S3 |
| Machine learning | scikit-learn · LightGBM · XGBoost · TensorFlow · Keras · MLflow |
| Platform and delivery | AWS · Docker · Kubernetes · FastAPI · Linux · GitHub Actions · Jenkins |
| Quality and tooling | uv · Ruff · ty · pytest · pre-commit · zizmor · Make · CMake · Git · GitHub Copilot |
| Analysis and visualisation | Apache Superset · Plotly · Matplotlib · seaborn · Jupyter |

## How I work

My recent repositories follow one standard; git-cheat-sheet shows it in full:

- **Protected `main`.** A change arrives through a pull request with signed commits and one required check; the rules are [kept as code](https://github.com/DmytroPalahin/git-cheat-sheet/tree/main/.github/rulesets) and [tested](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/tests/test_rulesets.py).
- **Supply chain.** Every GitHub Action is pinned to a commit hash, workflow tokens are read-only by default, [zizmor and actionlint](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.pre-commit-config.yaml) audit the workflows, and a release carries a [build-provenance attestation](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/SECURITY.md#verifying-a-release).
- **Reproducible environments.** uv with a committed lockfile, and [CI that fails](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.github/workflows/ci.yml) when the lockfile is out of date.
- **Checks before review.** Ruff, ty and pytest run as [pre-commit hooks](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.pre-commit-config.yaml) and again in CI, behind a single required check.
- **Decisions written down.** An [architecture document](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/docs/ARCHITECTURE.md), a [changelog](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/CHANGELOG.md) and Conventional Commits.

## Contact

[Email](mailto:dmytro.palahin@gmail.com) · [LinkedIn](https://www.linkedin.com/in/dmytro-palahin/) · [Telegram](https://t.me/dmitry_plhn) · [CV (PDF)](https://github.com/DmytroPalahin/cv-latex/raw/main/src/en/cv-dmytro-palahin-en.pdf)
