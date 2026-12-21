# CEA Engineering Audit

Каталог аудитов, инженерных обзоров и контрольных материалов по архиву formulas.

## Сводный аудит репозитория

- [FORMULAS Repository Audit — 21.12.2026 (RU)](FORMULAS_REPOSITORY_AUDIT_2026-12-21_RU.md)

  Выборочный read-only аудит основного дерева CEA: структура и масштаб, Smart Library, Edge Data Fabric, Execution Packages, CPBS, Control Center, Industrial Runtime, AsterX SCADA, BIO System, Plant Chemistry, математические модели, виджеты, Spatial System, Commerce, reverse-engineering corpus, Git LFS и дублирование файлов.

## Локальные аудиты и evidence в исходных проектах

| Материал | Путь | Назначение |
| --- | --- | --- |
| Server project baseline review | [SERVER_PROJECT_BASELINE_REVIEW.txt](../SERVER-0001/docs/SERVER_PROJECT_BASELINE_REVIEW.txt) | Исторический обзор базовой архитектуры сервера |
| Industrial Runtime critical review | [INDUSTRIAL_RUNTIME_CRITICAL_REVIEW.txt](../SERVER-0001/docs/INDUSTRIAL_RUNTIME_CRITICAL_REVIEW.txt) | Критические замечания к event runtime и FSM |
| Project corpus | [README.md](../SERVER-0001/docs/reverse-engineering/project-corpus/README.md) | Методика и результаты извлечения инженерного корпуса |
| CPBS hardware audit | [Hardware audit directory](../SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/) | Инвентаризация аппаратных источников, зависимостей и scan errors |
| Execution Package v0.2 | [Execution plan](../EXECUTION-PACKAGES/GOLDEN-GREENS/releases/v0.2/00_README_AND_EXECUTION_PLAN.md) | Requirements, interfaces, preliminary FMEA, verification planning |
| Edge Data Fabric v0.1 | [Architecture release](../EDGE-DATA-FABRIC/releases/v0.1/README_RU.md) | Draft architecture for local collection, persistence and synchronization |

## Правила использования

1. Сводные аудиты не заменяют исходные файлы и не становятся автоматически авторитетной спецификацией проекта.
2. У каждого вывода должен сохраняться provenance: commit, path, version/date и, где возможно, test/evidence reference.
3. Разделять FACT, INFERENCE, HYPOTHESIS и UNVERIFIED. Документационные заявления не приравнивать к поведению кода.
4. Не объединять поколения firmware, hardware, runtime или data contracts без проверки интерфейсов и идентичности ревизий.
5. Не считать simulation, static inspection или успешную сборку доказательством physical validation.
6. При обновлении аудита создавать новую датированную редакцию или явно фиксировать superseded status; не переписывать исторический baseline задним числом.

**Baseline сводного аудита:** commit `183b0fa0d2682a255d57d5df6eed115ed4e18834`, snapshot 2026-12-21.
