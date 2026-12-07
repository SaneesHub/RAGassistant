---
title: "Метрики CPU памяти сети и дисков"
project: "traffice_forecast"
priority: "P0"
product_version: "vSphere counters latest; состав зависит от объекта и версии"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/cpu_counters.html"
section: "Метрики CPU памяти сети и дисков"
---
# Метрики CPU памяти сети и дисков

Приоритет: P0. Ниже перечислены кандидаты, а не гарантированный набор для каждого хоста и ВМ. Наличие проверять через API конкретного vCenter.

## CPU

cpu.usage характеризует использование CPU. cpu.ready с rollup summation выражает время ожидания планировщика в миллисекундах. Большой ready не равнозначен большому usage: это разные стороны нагрузки. [CPU counters](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/cpu_counters.html).

Для одного vCPU при интервале Δ секунд процент ready вычисляется как 100·ready_ms/(1000·Δ). Если значение действительно суммировано по n vCPU за одинаковый интервал, средний процент на vCPU требует дополнительного деления на n. Сначала проверить смысл instance и агрегации; формула не универсальна для произвольного ready-ряда.

## Память

Active и consumed не взаимозаменяемы. Для mem.usage смысл процента зависит от объекта: у ВМ используется active относительно настроенного объёма, у хоста — consumed относительно физической памяти. Поэтому одинаковое имя метрики не означает одинаковую цель на разных уровнях. [Memory counters](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/memory_counters.html).

## Сеть и диски

Сетевые счётчики различают приём, передачу, скорость и пакеты; сохранять instance интерфейса и единицу. [Network counters](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/network_counters.html).

Для дисков различать объём передачи, количество операций и задержку. Например, numberRead с summation — число чтений за интервал; для получения IOPS делить на длительность интервала в секундах. Задержку в миллисекундах нельзя подменять скоростью передачи. [Disk I/O counters](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/disk_counters.html).

## Предложение для эксперимента

Начать с отдельных целей CPU usage и памяти для выбранного типа объекта; сеть и диски добавлять после проверки качества. При агрегации хостов проценты не складывать: сначала учитывать разные ёмкости и смысл показателя.

