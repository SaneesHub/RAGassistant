---
title: "Получение метрик через PerformanceManager и QueryPerf"
project: "traffice_forecast"
priority: "P0"
product_version: "vSphere Web Services API latest; целевая версия не выбрана"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.html"
section: "Получение метрик через PerformanceManager и QueryPerf"
---
# Получение метрик через PerformanceManager и QueryPerf

Приоритет: P0. PerformanceManager предоставляет статистику объектов vSphere. Для выбранного объекта QueryPerfProviderSummary сообщает возможности провайдера; QueryAvailablePerfMetric позволяет обнаружить доступные метрики за период; QueryPerf получает значения. Каталог perfCounter описывает счётчики. [PerformanceManager](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.html).

## Параметры запроса

PerfQuerySpec задаёт entity, metricId, startTime, endTime и intervalId. intervalId выражается в секундах. startTime исключается из результата, endTime включается. maxSample предназначен для real-time статистики и игнорируется для исторической. При пересечении нескольких интервалов хранения сервер может вернуть более крупный интервал. Проверять фактически полученные временные отметки, а не только параметры запроса. [PerfQuerySpec](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.QuerySpec.html).

## Предлагаемое поведение коллектора

Хранить для каждого ряда последнюю успешно записанную отметку. Повторный опрос небольшого перекрывающегося окна сочетать с идемпотентной записью. Не считать ответ пустого QueryPerf подтверждением нулевой нагрузки.

Пакеты объектов и временные окна ограничивать по измеренной длительности и размеру ответа. Универсального безопасного размера пакета в проекте нет. При ошибке пакета не продвигать общий watermark за неполученные данные.

Сохранять sampled_at, фактический интервал, идентичность объекта, counterId, instance, исходное значение и время получения. Запись привязывать к возвращённым sampleInfo; не генерировать временные отметки по ожидаемому шагу.

## Диагностика

При отсутствии ряда последовательно проверить объект и права, доступность метрики, real-time/исторический режим, период хранения и наличие фактических samples. Затем проверять преобразование единиц и запись в PostgreSQL.

