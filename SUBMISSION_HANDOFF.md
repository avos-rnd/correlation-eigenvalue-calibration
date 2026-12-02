# AAMLAD-2026: правки статьи о калибровке

## Текущий статус — только внутренняя проверка

По указанию автора от 2 декабря 2026 выполнены правки анонимной статьи и Figure 1.
**Финальный submission package, ZIP исходников, Authors' response, новый релиз и
подача в Meteor не готовятся.** Имена авторов остаются анонимизированными до
утверждения состава и реквизитов. Не загружайте эту версию как окончательную.

- [PDF с выделением изменённого текста тёмно-синим](manuscript_aamlad/main.pdf).
- [Исходник статьи](manuscript_aamlad/main.tex), [описания рисунков](manuscript_aamlad/DescriptionTexts.txt).
- [Новая Figure 1](manuscript_aamlad/figures/fig_graphical_abstract.pdf) и
  [PNG-превью](manuscript_aamlad/figures/fig_graphical_abstract.png).
- [Синхронизированные title, abstract и keywords](submission/METADATA.txt).
- [Происхождение правок и проверки](manuscript_aamlad/PREPARATION_NOTES.md).

Новых симуляций, подгонки константы и real-data benchmark нет. Figure 1 строится из
двух сохранённых CPU CSV; все 130 файлов evidence и их исходный манифест сохранены.

## Что нужно решить до отдельной финальной подготовки

1. Вычитать правки самим авторам и утвердить порядок авторов, affiliations со
   странами, email и corresponding author. Проверить running head и данные Meteor.
2. Уточнить у редакции запрет AI-/machine-generated content из письма: статья
   честно раскрывает ИИ-содействие. Не удалять disclosure и не заявлять согласование,
   которого нет. Получить редакционное разъяснение и выполнить его требования.
3. Только после отдельного разрешения подготовить final PDF, согласованный source
   ZIP, response по каждому пункту и новый версионный публичный release. Затем
   проверить сборку из ZIP, ссылки без авторизации и контрольные суммы assets.
4. По письму срок финальных материалов и регистрации — **5 декабря 2026**.
   Регистрацию, оплату и квитанцию выполняет автор; в этой задаче они не выполнялись.

## Не перепутать со старым snapshot

[Релиз от 13 октября](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/tag/aamlad-2026-review-20261013)
зафиксирован на `c465c0e402c9f71c2255e8687fc697b8da00e39e`. Репозиторий публичный;
`paper1-calibration-artifacts.zip` хранит сохранённые экспериментальные записи.
Его PDF и source snapshot старее текущих правок и не соответствуют новому рисунку.
Старый тег и scientific evidence не перезаписывать.

Историческая версия перед декабрьскими правками: 13 страниц, SHA-256
`3b6fe983fdcd721d1158a637396ef1eb79f7e6a1d5d5e8cf1549a420911ab6a0`,
commit `02a199d87a6f0525a29db87bc20f22aff8eed471`. Это не checksum обновлённого PDF.
