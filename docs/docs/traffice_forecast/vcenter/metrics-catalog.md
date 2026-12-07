---
title: "Каталог счётчиков и единицы измерения vSphere"
project: "traffice_forecast"
priority: "P0"
product_version: "vSphere Web Services API latest; доступность проверяется на сервере"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.html"
section: "Каталог счётчиков и единицы измерения vSphere"
---
# Каталог счётчиков и единицы измерения vSphere

Приоритет: P0. PerfCounterInfo содержит key, groupInfo, nameInfo, unitInfo, rollupType, statsType и уровни сбора. key идентифицирует счётчик в контексте системы; нельзя переносить числовой counterId из чужого примера как универсальную константу. Символьное имя удобно строить из группы, имени и rollup, например cpu.usage.average. [PerfCounterInfo](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.html).

PerfMetricId объединяет counterId и instance. В запросе instance="" означает агрегат, "*" — все экземпляры. Нельзя суммировать агрегат с его компонентами. [PerfMetricId](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.MetricId.html).

## Шкала процентов

Для unitInfo=percent Performance API использует сотые доли процента: 100 означает 1%, 2067 означает 20,67%. Преобразование p=v/100 применимо именно к этой единице, а не ко всем полям других API. raw и нормализованное значение хранить раздельно. [Единицы PerformanceManager](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.Unit.html).

## Предлагаемая запись справочника

Хранить vCenter, версию API, counterId, символьное имя, тип объекта, instance, исходную и целевую единицу, statsType, rollupType, уровень и правило преобразования. Отдельно фиксировать, является показатель текущим состоянием, скоростью или суммой за интервал.

average, maximum, latest и summation задают разные цели прогнозирования. Не смешивать их в одном ряду. Пропуск и невозможное значение отмечать флагом качества, не заменяя автоматически нулём. Масштабы kiloBytes и kiloBytesPerSecond сохранять явно; соглашение о переводе в байты документировать до расчётов.

