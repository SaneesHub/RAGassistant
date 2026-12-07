---
title: "LightGBM как математическая модель нагрузки"
project: "traffice_forecast"
priority: "P0"
product_version: "LightGBM stable 4.7.0; целевая версия не выбрана"
verified_at: "2026-11-27"
status: "reference_checked"
source_url: "https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html"
section: "LightGBM как математическая модель нагрузки"
---
# LightGBM как математическая модель нагрузки

Приоритет: P0. LightGBM относится к gradient boosting decision trees; исходная работа описывает способы эффективного обучения, включая GOSS и EFB. Эти механизмы не означают автоматического построения временных признаков. [Статья LightGBM](https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html).

## Математическая постановка

Для горизонта h обучается функция ŷ(t+h|t)=F_h(x_t). Представление бустинга: F_M(x)=F_0(x)+η·Σ[m=1..M] f_m(x), где f_m — дерево, η — шаг, M — число итераций. Оптимизируется выбранная функция потерь на обучающей выборке; признаки x_t должны быть доступны к t.

Для squared error цель — условное среднее; для absolute error — условная медиана. Сезонность передаётся лагами и календарём, а не порядком строк сама по себе.

## Параметры

num_leaves регулирует сложность leaf-wise дерева; max_depth ограничивает глубину; min_data_in_leaf помогает ограничить переобучение. Один max_depth не заменяет настройки остальных ограничений. Подбирать сложность по временной validation. [Настройка LightGBM](https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html).

В Python доступны LGBMRegressor и Booster; выбранный интерфейс должен быть одинаково описан для обучения и инференса. [Python API](https://lightgbm.readthedocs.io/en/stable/Python-API.html).

Early stopping требует validation и метрику. В режиме boosting_type=dart соответствующий callback не выполняет раннюю остановку. Финальный test не использовать как eval_set для подбора числа итераций. [early_stopping](https://lightgbm.readthedocs.io/en/stable/pythonapi/lightgbm.early_stopping.html).

## Предлагаемая последовательность

Сначала проверить подготовку рядов и baseline, затем небольшую модель и временные folds, после этого параметры и квантили. Зафиксировать seed, версии, признаки и число потоков. Важность признаков не доказывает причинность. Готового кода обучения traffice_forecast эта статья не задаёт.

