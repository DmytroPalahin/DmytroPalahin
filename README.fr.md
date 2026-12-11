<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/hero/fr-dark-narrow.svg">
  <source media="(max-width: 640px)" srcset="assets/hero/fr-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/fr-dark.svg">
  <img src="assets/hero/fr-light.svg" width="100%" alt="Data Engineer et MLOps à Paris. Pipelines de données, outillage développeur et systèmes ML. Trois ans chez Société Générale Assurances ; diplôme d’ingénieur de Sup Galilée, 2026.">
</picture>

<p align="center"><sub><a href="README.md">English</a> · <b>Français</b> · <a href="README.ru.md">Русский</a> · <a href="README.ua.md">Українська</a></sub></p>

Je tiens à des systèmes testés, reproductibles et documentés : les dépôts ci-dessous sont construits ainsi. Ma formation porte sur les mathématiques appliquées, les probabilités, les statistiques et l’optimisation, et je m’intéresse à la recherche quantitative, au trading systématique et aux données de marché. Je travaille en français, anglais, ukrainien et russe.

## Projets

### Data engineering et machine learning

- **[phishing-email-detection-system](https://github.com/DmytroPalahin/phishing-email-detection-system)** — PhishGuard : détection explicable d’e-mails de phishing, conçue pour la production. Il analyse le MIME brut, le HTML et les messages vocaux, note chaque message avec un ensemble TF-IDF et LightGBM calibré, et explique chaque verdict.<br><sub>Python · scikit-learn · LightGBM · Whisper · FastAPI · Docker · Kubernetes</sub>
- **[fx-rates-airflow](https://github.com/DmytroPalahin/fx-rates-airflow)** — Taux de change quotidiens de la BCE et de la Banque nationale d’Ukraine, orchestrés avec Apache Airflow 3 : couche brute sur S3, entrepôt Postgres, contrôles de qualité des données et alertes d’anomalies.<br><sub>Python · Apache Airflow 3 · PostgreSQL · S3 · Docker Compose</sub>

### Outillage et documentation as code

- **[git-cheat-sheet](https://github.com/DmytroPalahin/git-cheat-sheet)** — Une référence Git moderne, du premier commit à la réécriture d’historique, en quatre langues. Une seule source Markdown produit le site web et les PDF prêts à imprimer.<br><sub>Markdown · Python · GitHub Actions · GitHub Pages</sub>
- **[cv-latex](https://github.com/DmytroPalahin/cv-latex)** — Mon CV en LaTeX, en anglais et en français, compilé et vérifié par GitHub Actions : une page, extraction du texte contrôlée avec six parseurs PDF, liens testés chaque semaine.<br><sub>LaTeX · Python · GitHub Actions</sub>
- **[apprenticeship-report](https://github.com/DmytroPalahin/apprenticeship-report)** — Rapport d’alternance 2023–2026 en français et en anglais : 19 missions de data engineering et de MLOps chez Société Générale Assurances. Une structure, deux éditions, des schémas écrits en code.<br><sub>LuaLaTeX · KOMA-Script · TikZ · Python · GitHub Actions</sub>

### Algorithmes et programmation système

- **[aco-tsp](https://github.com/DmytroPalahin/aco-tsp)** — Optimisation par colonies de fourmis pour le problème du voyageur de commerce : une bibliothèque C11 testée et un outil en ligne de commande.<br><sub>C11 · CMake</sub>
- **[battleship](https://github.com/DmytroPalahin/battleship)** — Bataille navale en C11 et GTK 3 : architecture MVC, moteur de jeu sans dépendance et trois niveaux d’IA dont la force est mesurée.<br><sub>C11 · GTK 3 · CMake · sanitizers</sub>
- **[cellular-automata](https://github.com/DmytroPalahin/cellular-automata)** — Cellula : un moteur d’automates cellulaires pour des grilles de toute dimension, avec un langage de règles, des définitions XML et un visualiseur Swing.<br><sub>Java 21 · Maven · Swing</sub>
- **[leet-code](https://github.com/DmytroPalahin/leet-code)** — Solutions LeetCode en Python, classées par thème : un fichier par problème, avec l’énoncé, la solution et ses tests unitaires.<br><sub>Python · pytest · Ruff · uv</sub>

### Marchés

- **[sessions-indicator](https://github.com/DmytroPalahin/sessions-indicator)** — Un indicateur TradingView pour les sessions de trading : killzones ICT, plus hauts et plus bas de la session et de la veille, opening range, initial balance et tableau de bord, avec passage automatique à l’heure d’été.<br><sub>Pine Script v6 · Python</sub>

### Autres dépôts

- [uvkit](https://github.com/DmytroPalahin/uvkit) — génération de projets Python avec uv, Ruff et pytest, en préparation
- [logistics-center-placement](https://github.com/DmytroPalahin/logistics-center-placement) — localisation d’entrepôts modélisée en PLNE et résolue avec CPLEX, avec heuristiques gloutonnes et descente stochastique
- [hsReact](https://github.com/DmytroPalahin/hsReact) — systèmes et processus de réaction modélisés en Haskell
- [Anomaly_Detection](https://github.com/DmytroPalahin/Anomaly_Detection) — détection d’anomalies par étiquetage partiel des données, en Python
- [Reconnaisseur_de_Langue](https://github.com/DmytroPalahin/Reconnaisseur_de_Langue) — un perceptron pour l’identification de langue, écrit de zéro en C
- [Filtering_Images](https://github.com/DmytroPalahin/Filtering_Images) — filtrage du bruit impulsionnel dans les images vidéo : l’article de 2021 et ses pages de démonstration
- [nosql-notes](https://github.com/DmytroPalahin/nosql-notes) — notes et exercices sur les bases NoSQL : Redis, MongoDB
- [Atlas](https://github.com/DmytroPalahin/Atlas) — une application web de découverte de films en Next.js et TypeScript, projet d’équipe
- [web-petits-trains](https://github.com/DmytroPalahin/web-petits-trains) — un simulateur de trains dans le navigateur, en JavaScript
- [portfolio-classic](https://github.com/DmytroPalahin/portfolio-classic) — un site portfolio multilingue en PHP et XSLT

## Expérience et formation

**Data Engineer / MLOps, alternance** · Société Générale Assurances, La Défense · 09/2023 – 08/2026

- **Migration automatisée SAS → Python** basée sur GitHub Copilot : prompt engineering, Skills réutilisables et contexte persistant, validée par une suite de tests à deux niveaux.<br><sub>Python · Polars · DuckDB · AWS S3</sub>
- **Pipeline de migration de 500+ Go de datasets SAS vers AWS S3**, conçu et automatisé, qui les a ouverts aux équipes Data.<br><sub>Python · fsspec · smbfs · Bash</sub>
- **3 extensions VS Code** développées et déployées pour la plateforme Data interne utilisée par 30+ Data Scientists et Analysts ; maintenance de 35+ extensions et de `code-server` pour 40+ utilisateurs.<br><sub>TypeScript · Python · Linux</sub>
- **Dashboard de monitoring suivant 10+ KPI opérationnels** pour le callbot Zaion, et analyse d’un an de données de production qui a identifié les principales causes d’erreurs et abouti à 3 recommandations.<br><sub>Apache Superset · PostgreSQL · pandas</sub>

**Formation** — Diplôme d’ingénieur en informatique, Sup Galilée, 2023–2026 · Classe préparatoire intégrée, Université Sorbonne Paris Nord, 2021–2023

**Publication** — Méthode de filtrage du bruit impulsionnel dans les images vidéo, *Informatics and Mathematical Methods in Simulation*, vol. 11 (2021), n° 4 ([dépôt](https://github.com/DmytroPalahin/Filtering_Images))

## Stack

| Domaine | Technologies |
| --- | --- |
| Langages | Python · SQL · C · C++ · TypeScript · JavaScript · Java · Julia · Haskell · Bash · MATLAB · LaTeX · Pine Script |
| Data engineering | Apache Spark · PySpark · Apache Airflow · dbt · Kafka · Polars · DuckDB · pandas · NumPy · PostgreSQL · MySQL · BigQuery · Oracle · AWS S3 |
| Machine learning | scikit-learn · LightGBM · XGBoost · TensorFlow · Keras · MLflow |
| Plateforme et déploiement | AWS · Docker · Kubernetes · FastAPI · Linux · GitHub Actions · Jenkins |
| Qualité et outillage | uv · Ruff · ty · pytest · pre-commit · zizmor · Make · CMake · Git · GitHub Copilot |
| Analyse et visualisation | Apache Superset · Plotly · Matplotlib · seaborn · Jupyter |

## Ma façon de travailler

Mes dépôts récents suivent un même standard ; git-cheat-sheet le montre en entier :

- **`main` protégée.** Une modification passe par une pull request aux commits signés et par un seul contrôle obligatoire ; les règles sont [versionnées dans le dépôt](https://github.com/DmytroPalahin/git-cheat-sheet/tree/main/.github/rulesets) et [testées](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/tests/test_rulesets.py).
- **Chaîne d’approvisionnement.** Chaque GitHub Action est épinglée à un hash de commit, les jetons des workflows sont en lecture seule par défaut, [zizmor et actionlint](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.pre-commit-config.yaml) auditent les workflows, et une release porte une [attestation de provenance](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/SECURITY.md#verifying-a-release).
- **Environnements reproductibles.** uv avec un fichier de verrouillage versionné, et une [CI qui échoue](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.github/workflows/ci.yml) quand il n’est plus à jour.
- **Contrôles avant la revue.** Ruff, ty et pytest s’exécutent en [hooks pre-commit](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/.pre-commit-config.yaml) puis en CI, derrière un seul contrôle obligatoire.
- **Décisions écrites.** Un [document d’architecture](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/docs/ARCHITECTURE.md), un [changelog](https://github.com/DmytroPalahin/git-cheat-sheet/blob/main/CHANGELOG.md) et des Conventional Commits.

## Contact

[E-mail](mailto:dmytro.palahin@gmail.com) · [LinkedIn](https://www.linkedin.com/in/dmytro-palahin/) · [Telegram](https://t.me/dmitry_plhn) · [CV (PDF)](https://github.com/DmytroPalahin/cv-latex/raw/main/src/fr/cv-dmytro-palahin-fr.pdf)
