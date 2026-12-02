# AAMLAD-2026: правки статьи о калибровке

## Текущий статус — именная ревизия для авторской проверки

2 декабря 2026 пользователь предоставил пять авторов в порядке: Albert Nasybullin,
Artem Tuzov, Safina Mukhamedshina, Artem Mikhailin, Dmitrii Vizitei. Общая аффилиация:
Innopolis University, Innopolis, Russian Federation. **Corresponding authors —
Albert Nasybullin и Artem Tuzov**; все email внесены в статью и метаданные.

Локальный submission-review package, source ZIP и черновик Authors' response
подготовлены по отдельному поручению и обновляются с именами. Публикация исходников
не означает финальную подачу, согласование AI-policy или выпуск proceedings.
**Не загружайте комплект как окончательный, пока не закрыты оставшиеся условия.**
Новый публичный release и подача в Meteor не выполнялись.

- [PDF с выделением изменённого текста тёмно-синим](manuscript_aamlad/main.pdf).
- [Исходник статьи](manuscript_aamlad/main.tex), [описания рисунков](manuscript_aamlad/DescriptionTexts.txt).
- [Supplementary Notes: протокол и история прогонов](manuscript_aamlad/supplement.pdf)
  ([исходник](manuscript_aamlad/supplement.tex)): подробности перенесены из §4–5,
  без новых экспериментов и без удаления существенных оговорок из статьи.
- [Новая Figure 1](manuscript_aamlad/figures/fig_graphical_abstract.pdf) и
  [PNG-превью](manuscript_aamlad/figures/fig_graphical_abstract.png).
- [Синхронизированные title, abstract и keywords](submission/METADATA.txt).
- [Происхождение правок и проверки](manuscript_aamlad/PREPARATION_NOTES.md).

Новых симуляций, подгонки константы и real-data benchmark нет. Figure 1 строится из
двух сохранённых CPU CSV; все 130 файлов evidence и их исходный манифест сохранены.

## Что нужно решить до отдельной финальной подготовки

1. Вычитать правки всеми соавторами. Пользователь уже предоставил порядок, общую
   аффилиацию/страну, все email и двух corresponding authors; перенести эти данные
   в Meteor и проверить, какие контактные роли допускает портал.
2. Уточнить у редакции запрет AI-/machine-generated content из письма: статья
   честно раскрывает ИИ-содействие. Не удалять disclosure и не заявлять согласование,
   которого нет. Получить редакционное разъяснение и выполнить его требования.
3. После финального согласования синхронизировать PDF, source ZIP и response по
   каждому пункту; проверить сборку из ZIP, публичные ссылки и контрольные суммы.
   Новый публичный release возможен только по отдельному разрешению и не является
   условием подготовки локального submission-review package.
4. По письму срок финальных материалов и регистрации — **5 декабря 2026**.
   Регистрацию, оплату и квитанцию выполняет автор; в этой задаче они не выполнялись.

## Не перепутать со старым snapshot

[Релиз от 13 октября](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/tag/aamlad-2026-review-20261013)
зафиксирован на `c465c0e402c9f71c2255e8687fc697b8da00e39e`. Репозиторий публичный;
`paper1-calibration-artifacts.zip` хранит сохранённые экспериментальные записи.
Его PDF и source snapshot старее текущих правок и не соответствуют новому рисунку.
Старый тег и scientific evidence не перезаписывать. Упоминание private access в
описании октябрьского релиза относится к прежнему состоянию и устарело: репозиторий
и [архив экспериментов](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/download/aamlad-2026-review-20261013/paper1-calibration-artifacts.zip)
доступны без авторизации. Для текущей ревизии используйте ссылки выше, а не старые
указания по доступу из описания релиза.

Историческая версия перед декабрьскими правками: 13 страниц, SHA-256
`3b6fe983fdcd721d1158a637396ef1eb79f7e6a1d5d5e8cf1549a420911ab6a0`,
commit `02a199d87a6f0525a29db87bc20f22aff8eed471`. Это не checksum обновлённого PDF.
