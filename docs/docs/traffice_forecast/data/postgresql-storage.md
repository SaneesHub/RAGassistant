---
title: "Хранение фактов и прогнозов в PostgreSQL"
project: "traffice_forecast"
priority: "P1"
product_version: "PostgreSQL 16 reference; версия целевого проекта не выбрана"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://www.postgresql.org/docs/16/sql-insert.html"
section: "Хранение фактов и прогнозов в PostgreSQL"
---
# Хранение фактов и прогнозов в PostgreSQL

Приоритет: P1. PostgreSQL INSERT поддерживает ON CONFLICT для обработки нарушения подходящего уникального ограничения или индекса. Это позволяет повторно записывать логически ту же точку без появления второй строки, но правило выбора обновляемых полей задаёт приложение. [INSERT](https://www.postgresql.org/docs/16/sql-insert.html).

timestamptz сохраняет момент времени с нормализацией в UTC; отображение зависит от TimeZone сессии. Исходное название временной зоны при этом не сохраняется. [Date Time Types](https://www.postgresql.org/docs/16/datatype-datetime.html).

## Предлагаемая логическая модель

Это описание сущностей, а не готовая SQL-схема traffice_forecast.

| Сущность | Основные данные |
|---|---|
| Объект | vCenter, устойчивый ID, тип, история конфигурации |
| Метрика | имя, counterId, единица, instance, statsType, rollup |
| Факт | объект, метрика, sampled_at, interval, raw, normalized, quality |
| Выпуск прогноза | issued_at, конец доступных данных, model_version |
| Точка прогноза | выпуск, объект, метрика, target_time, horizon, quantile, value |
| Запуск обучения | версия данных, интервалы train/validation, признаки, результаты |

Предлагаемый ключ факта: vCenter + объект + счётчик + instance + interval + sampled_at. При смене смысла или единицы нужен новый вариант ряда. received_at хранить отдельно от sampled_at.

Для прогнозов issued_at и target_time различны: один target_time может иметь много выпусков. В уникальный ключ включать выпуск и квантиль; разные модели и горизонты не должны перезаписывать друг друга случайно.

## Повторная запись и исправления

Определить, разрешено ли исправление фактов и как оно отражается в версии датасета. Записывать пакет транзакционно; watermark продвигать после commit. Позднее исправление истории не должно незаметно попадать в исторический backtest как будто оно было известно раньше.

