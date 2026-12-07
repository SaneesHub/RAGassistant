---
title: Реестр первоисточников базы знаний
project: devops_rag_assistant
priority: P0
section: Проверка происхождения материалов
product_version: Версии документации перечислены в статьях
verified_at: 2026-11-27
status: reference_checked
---
# Реестр первоисточников базы знаний

Приоритет: P0. Материалы корпуса — краткие тематические изложения и явно обозначенные предложения для traffice_forecast. Полные сайты, PDF и исходные репозитории в индекс не копировались. Технические ссылки проверены 27 ноября 2026 года.

Версии latest и stable могут измениться. Дата проверки не подтверждает совместимость с пока не выбранными версиями целевого проекта. Официальные примеры сообщества pyVmomi служат иллюстрациями и не приравниваются к обязательным API-контрактам.

| Источник | Ресурс | Статьи корпуса |
|---|---|---|
| S01 | [github.com/vmware/pyvmomi/blob/master/README.rst](https://github.com/vmware/pyvmomi/blob/master/README.rst) | [Инвентарь vCenter и Python SDK pyVmomi](traffice_forecast/vcenter/inventory-and-access.md) |
| S02 | [github.com/vmware/pyvmomi-community-samples/blob/master/samples/vm_perf_example.py](https://github.com/vmware/pyvmomi-community-samples/blob/master/samples/vm_perf_example.py) | [Инвентарь vCenter и Python SDK pyVmomi](traffice_forecast/vcenter/inventory-and-access.md) |
| S03 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.html) | [Получение метрик через PerformanceManager и QueryPerf](traffice_forecast/vcenter/performance-api.md); [Интервалы сбора и глубина истории vCenter](traffice_forecast/vcenter/collection-and-retention.md) |
| S04 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.QuerySpec.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.QuerySpec.html) | [Получение метрик через PerformanceManager и QueryPerf](traffice_forecast/vcenter/performance-api.md) |
| S05 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.HistoricalInterval.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.HistoricalInterval.html) | [Интервалы сбора и глубина истории vCenter](traffice_forecast/vcenter/collection-and-retention.md) |
| S06 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.ProviderSummary.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.ProviderSummary.html) | [Интервалы сбора и глубина истории vCenter](traffice_forecast/vcenter/collection-and-retention.md) |
| S07 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.html) | [Каталог счётчиков и единицы измерения vSphere](traffice_forecast/vcenter/metrics-catalog.md) |
| S08 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.MetricId.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.MetricId.html) | [Каталог счётчиков и единицы измерения vSphere](traffice_forecast/vcenter/metrics-catalog.md) |
| S09 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.Unit.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/vim.PerformanceManager.CounterInfo.Unit.html) | [Каталог счётчиков и единицы измерения vSphere](traffice_forecast/vcenter/metrics-catalog.md) |
| S10 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/cpu_counters.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/cpu_counters.html) | [Метрики CPU памяти сети и дисков](traffice_forecast/vcenter/resource-metrics.md) |
| S11 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/memory_counters.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/memory_counters.html) | [Метрики CPU памяти сети и дисков](traffice_forecast/vcenter/resource-metrics.md) |
| S12 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/network_counters.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/network_counters.html) | [Метрики CPU памяти сети и дисков](traffice_forecast/vcenter/resource-metrics.md) |
| S13 | [developer.broadcom.com/xapis/vsphere-web-services-api/latest/disk_counters.html](https://developer.broadcom.com/xapis/vsphere-web-services-api/latest/disk_counters.html) | [Метрики CPU памяти сети и дисков](traffice_forecast/vcenter/resource-metrics.md) |
| S14 | [pandas.pydata.org/docs/user_guide/timeseries.html](https://pandas.pydata.org/docs/user_guide/timeseries.html) | [Качество данных и временная сетка](traffice_forecast/data/quality-and-preprocessing.md) |
| S15 | [scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html](https://scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html) | [Признаки и горизонты прогнозирования](traffice_forecast/forecasting/features-and-targets.md) |
| S16 | [pandas.pydata.org/docs/user_guide/window.html](https://pandas.pydata.org/docs/user_guide/window.html) | [Признаки и горизонты прогнозирования](traffice_forecast/forecasting/features-and-targets.md) |
| S17 | [otexts.com/fpp3/toolbox.html](https://otexts.com/fpp3/toolbox.html) | [Математические модели базового прогноза](traffice_forecast/forecasting/baseline-models.md) |
| S18 | [scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) | [Проверка по времени и защита от утечки](traffice_forecast/forecasting/backtesting.md) |
| S19 | [scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_pinball_loss.html](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_pinball_loss.html) | [Ошибки прогноза и квантильные интервалы](traffice_forecast/forecasting/metrics-and-uncertainty.md) |
| S20 | [scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html) | [Ошибки прогноза и квантильные интервалы](traffice_forecast/forecasting/metrics-and-uncertainty.md) |
| S21 | [scikit-learn.org/stable/modules/generated/sklearn.metrics.root_mean_squared_error.html](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.root_mean_squared_error.html) | [Ошибки прогноза и квантильные интервалы](traffice_forecast/forecasting/metrics-and-uncertainty.md) |
| S22 | [lightgbm.readthedocs.io/en/stable/Parameters.html](https://lightgbm.readthedocs.io/en/stable/Parameters.html) | [Ошибки прогноза и квантильные интервалы](traffice_forecast/forecasting/metrics-and-uncertainty.md) |
| S23 | [lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html](https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html) | [LightGBM как математическая модель нагрузки](traffice_forecast/forecasting/lightgbm-model.md) |
| S24 | [proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html](https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html) | [LightGBM как математическая модель нагрузки](traffice_forecast/forecasting/lightgbm-model.md) |
| S25 | [lightgbm.readthedocs.io/en/stable/Python-API.html](https://lightgbm.readthedocs.io/en/stable/Python-API.html) | [LightGBM как математическая модель нагрузки](traffice_forecast/forecasting/lightgbm-model.md) |
| S26 | [lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.early_stopping.html](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.early_stopping.html) | [LightGBM как математическая модель нагрузки](traffice_forecast/forecasting/lightgbm-model.md) |
| S27 | [www.postgresql.org/docs/16/sql-insert.html](https://www.postgresql.org/docs/16/sql-insert.html) | [Хранение фактов и прогнозов в PostgreSQL](traffice_forecast/data/postgresql-storage.md) |
| S28 | [www.postgresql.org/docs/16/datatype-datetime.html](https://www.postgresql.org/docs/16/datatype-datetime.html) | [Хранение фактов и прогнозов в PostgreSQL](traffice_forecast/data/postgresql-storage.md) |
| S29 | [www.postgresql.org/docs/16/ddl-partitioning.html](https://www.postgresql.org/docs/16/ddl-partitioning.html) | [Индексы партиционирование и срок хранения](traffice_forecast/data/postgresql-performance.md) |
| S30 | [www.postgresql.org/docs/16/indexes-types.html](https://www.postgresql.org/docs/16/indexes-types.html) | [Индексы партиционирование и срок хранения](traffice_forecast/data/postgresql-performance.md) |
| S31 | [fastapi.tiangolo.com/async/](https://fastapi.tiangolo.com/async/) | [Python и FastAPI для сервиса прогнозов](traffice_forecast/backend/python-and-fastapi.md) |
| S32 | [docs.python.org/3.11/library/asyncio-task.html](https://docs.python.org/3.11/library/asyncio-task.html) | [Python и FastAPI для сервиса прогнозов](traffice_forecast/backend/python-and-fastapi.md) |
| S33 | [fastapi.tiangolo.com/advanced/events/](https://fastapi.tiangolo.com/advanced/events/) | [Python и FastAPI для сервиса прогнозов](traffice_forecast/backend/python-and-fastapi.md) |
| S34 | [fastapi.tiangolo.com/tutorial/background-tasks/](https://fastapi.tiangolo.com/tutorial/background-tasks/) | [Python и FastAPI для сервиса прогнозов](traffice_forecast/backend/python-and-fastapi.md) |
| S35 | [redis.io/docs/latest/commands/set/](https://redis.io/docs/latest/commands/set/) | [Redis для кеширования прогнозов](traffice_forecast/backend/redis-cache.md) |
| S36 | [redis.io/docs/latest/develop/clients/redis-py/](https://redis.io/docs/latest/develop/clients/redis-py/) | [Redis для кеширования прогнозов](traffice_forecast/backend/redis-cache.md) |
| S37 | [redis.io/docs/latest/develop/data-types/streams/](https://redis.io/docs/latest/develop/data-types/streams/) | [Redis Streams и повторная обработка заданий](traffice_forecast/backend/redis-streams.md) |
| S38 | [grafana.com/docs/grafana/latest/datasources/postgres/query-editor/](https://grafana.com/docs/grafana/latest/datasources/postgres/query-editor/) | [Grafana для сравнения факта и прогноза](traffice_forecast/operations/grafana-dashboards.md) |
| S39 | [grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/nodata-and-error-states/) | [Прогнозные алерты и отсутствие данных](traffice_forecast/operations/grafana-alerts.md) |
| S40 | [grafana.com/docs/grafana/latest/alerting/](https://grafana.com/docs/grafana/latest/alerting/) | [Прогнозные алерты и отсутствие данных](traffice_forecast/operations/grafana-alerts.md) |
| S41 | [lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.Booster.html](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.Booster.html) | [Версионирование модели и контроль качества](traffice_forecast/forecasting/model-lifecycle.md) |
| S42 | [developers.llamaindex.ai/python/framework/module_guides/loading/ingestion_pipeline/](https://developers.llamaindex.ai/python/framework/module_guides/loading/ingestion_pipeline/) | [Наполнение и проверка базы знаний RAG](rag/knowledge-pipeline.md) |
| S43 | [github.com/pgvector/pgvector](https://github.com/pgvector/pgvector) | [Наполнение и проверка базы знаний RAG](rag/knowledge-pipeline.md) |

## Порядок обновления

Перед изменением статьи проверить относящийся к ней раздел первоисточника, выбранную версию и ограничения. Обновить текст, product_version и verified_at, затем выполнить индексацию и контрольные вопросы. Внутренние гипотезы не превращать в подтверждённые решения только из-за обновления даты.

Машинный реестр находится в docs/evaluation/sources.json вне индексируемого каталога. Технический статус reference_checked означает проверку документационного основания, а не испытание функций на действующем vCenter.

