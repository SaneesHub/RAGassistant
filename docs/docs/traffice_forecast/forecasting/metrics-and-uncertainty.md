---
title: "Ошибки прогноза и квантильные интервалы"
project: "traffice_forecast"
priority: "P0"
product_version: "Общие определения; LightGBM stable quantile"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_pinball_loss.html"
section: "Ошибки прогноза и квантильные интервалы"
---
# Ошибки прогноза и квантильные интервалы

Приоритет: P0. Обозначим ошибку e_i=y_i−ŷ_i.

MAE=(1/n)Σ|e_i| измеряет среднюю абсолютную ошибку в единицах цели. [mean_absolute_error](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html).

RMSE=sqrt((1/n)Σe_i²) сильнее реагирует на большие отклонения. [root_mean_squared_error](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.root_mean_squared_error.html).

Pinball loss для квантиля q: ρ_q(e)=max(q·e,(q−1)·e), 0<q<1. При q=0,5 минимизация соответствует оцениванию медианы. [mean_pinball_loss](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_pinball_loss.html).

## Квантили LightGBM

objective=quantile и параметр alpha задают обучение выбранного квантиля. Отдельные оценки q=0,1 и q=0,9 можно использовать как номинальный 80-процентный интервал будущего значения. Это не доверительный интервал параметра модели и не гарантия покрытия на новых режимах. [Параметры LightGBM](https://lightgbm.readthedocs.io/en/stable/Parameters.html).

## Предлагаемый отчёт качества

Считать MAE и RMSE отдельно по горизонту и объекту; при сводном результате заранее определить веса. Процентные цели оценивать в процентных пунктах, а не путать их с относительными процентами.

Для интервала [L_i,U_i] вычислять coverage=(1/n)Σ1[L_i≤y_i≤U_i] и среднюю ширину. Проверять покрытие по горизонтам, серверам и высоким нагрузкам. Пересечение квантилей L>U считать дефектом; сортировка границ сама по себе не калибрует покрытие.

MAPE при нулевых или малых значениях нестабильна по определению деления на факт; не делать её единственной метрикой. Для перегрузки отдельно оценивать пропущенные превышения порога и ложные тревоги на выбранном горизонте. Порог и допустимая цена ошибки ещё не утверждены.

