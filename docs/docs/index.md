---
title: Назначение базы знаний
project: traffice_forecast
priority: P0
verified_at: 2026-11-27
status: scope_confirmed
section: Навигация по базе знаний
product_version: Версии целевого traffice_forecast ещё не выбраны
---

# Назначение базы знаний

Эта база помогает разрабатывать отдельный проект `traffice_forecast`:
прогнозирование нагрузки инфраструктуры vCenter на Python, FastAPI,
LightGBM, Grafana, PostgreSQL и Redis.

RAG-ассистент работает отдельно; интеграция в `traffice_forecast` пока не планируется.
В базу включаются документация, математические модели и описания проектных решений.
Готовый прикладной код `traffice_forecast` пока не добавляется.

Конкретные объекты прогнозирования, горизонты, метрики и версии компонентов
ещё не зафиксированы в документации.

## P0 Сбор данных и корректное прогнозирование

1. [Границы проекта](traffice_forecast/project-scope.md).
2. [Инвентарь и pyVmomi](traffice_forecast/vcenter/inventory-and-access.md).
3. [PerformanceManager и QueryPerf](traffice_forecast/vcenter/performance-api.md).
4. [Интервалы и хранение vCenter](traffice_forecast/vcenter/collection-and-retention.md).
5. [Каталог счётчиков и единицы](traffice_forecast/vcenter/metrics-catalog.md).
6. [CPU, память, сеть и диски](traffice_forecast/vcenter/resource-metrics.md).
7. [Качество данных](traffice_forecast/data/quality-and-preprocessing.md).
8. [Признаки и горизонты](traffice_forecast/forecasting/features-and-targets.md).
9. [Математические baseline-модели](traffice_forecast/forecasting/baseline-models.md).
10. [Backtesting без утечки](traffice_forecast/forecasting/backtesting.md).
11. [Метрики и квантильные интервалы](traffice_forecast/forecasting/metrics-and-uncertainty.md).
12. [Модель LightGBM](traffice_forecast/forecasting/lightgbm-model.md).
13. [Наполнение и проверка самого RAG](rag/knowledge-pipeline.md).

## P1 Сервис и эксплуатация

- [Предлагаемая архитектура](traffice_forecast/architecture.md).
- [PostgreSQL: факты и прогнозы](traffice_forecast/data/postgresql-storage.md).
- [Индексы и партиционирование](traffice_forecast/data/postgresql-performance.md).
- [Python и FastAPI](traffice_forecast/backend/python-and-fastapi.md).
- [Redis: кеш](traffice_forecast/backend/redis-cache.md).
- [Redis Streams: задания](traffice_forecast/backend/redis-streams.md).
- [Grafana: панели](traffice_forecast/operations/grafana-dashboards.md).
- [Grafana: алерты](traffice_forecast/operations/grafana-alerts.md).
- [Жизненный цикл модели](traffice_forecast/forecasting/model-lifecycle.md).
- [Диагностика](traffice_forecast/operations/troubleshooting.md).

## Происхождение и статус материалов

[Реестр первоисточников](sources.md) связывает статьи с 43 ресурсами.
Дата проверки материалов — 27 ноября 2026 года. Технические статьи основаны
на документации; заголовки «предлагаемый» обозначают варианты, требующие выбора
для traffice_forecast. Они не описывают готовую реализацию.

Подготовлены 23 тематические статьи, эта вводная страница и реестр источников.
Файлы являются исходным корпусом: доступность содержания в ответах зависит
от успешной индексации через API. 44 контрольных вопроса находятся вне корпуса
в docs/evaluation/questions.json.
