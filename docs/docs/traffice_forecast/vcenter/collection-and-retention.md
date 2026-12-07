---
title: "Интервалы сбора и глубина истории vCenter"
project: "traffice_forecast"
priority: "P0"
product_version: "vSphere Web Services API latest; конфигурация окружения неизвестна"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.HistoricalInterval.html"
section: "Интервалы сбора и глубина истории vCenter"
---
# Интервалы сбора и глубина истории vCenter

Приоритет: P0. PerfInterval описывает samplingPeriod, length, level и enabled. Для vCenter исторические интервалы управляют агрегацией и хранением статистики; samplingPeriod задаёт шаг, length — длительность хранения. Значения читать из конкретного окружения. [PerfInterval](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.HistoricalInterval.html).

PerfProviderSummary содержит currentSupported, summarySupported и refreshRate. Последний относится к real-time статистике; исторические запросы используют доступные исторические интервалы. Наличие текущих данных не гарантирует такую же глубину истории. [PerfProviderSummary](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.ProviderSummary.html).

Повышение уровней сбора увеличивает объём данных и нагрузку на vCenter. Менять их только после оценки стоимости и согласования с владельцем инфраструктуры. [Операции PerformanceManager](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.html).

## Предлагаемый паспорт истории

Для каждого окружения заполнить таблицу: интервал, retention, уровень, перечень нужных метрик, доля пропусков и фактический срок доступности. Числа из документации нельзя считать настройками действующего сервера.

Если модель требует 5-минутные точки, а старая история доступна лишь с часовым шагом, интерполяция не восстанавливает реальные краткие пики. Либо регулярно сохранять детализацию самостоятельно, либо пересмотреть постановку прогноза.

Частоту опроса согласовывать с интервалом генерации. Более частый запрос не создаёт новые samples. Длительность локального хранения выбирать по эксперименту, сезонности и объёму данных; в traffice_forecast она пока не утверждена.

