# Lab 3 — аудит sequence-діаграм

**Що перевірено:** перші версії трьох діаграм проти `spec.md`, ER-моделі (Lab 1) і сценаріїв Gherkin
та EARS (Lab 2). За чеклістом: учасники ↔ сутності, кроки ↔ Given/When/Then, рядки Examples ↔ гілки,
activation bars, return-повідомлення, назви викликів.

**Правило виправлення:** спершу змінюється spec (критерій), потім діаграми перегенеровуються під нього.

## Топ-3 розбіжності

| # | Розбіжність | Проти чого | Виправлення через spec | Статус |
|---|---|---|---|---|
| 1 | У v1 учасники називалися `OtpService` і `OtpRepository`, повідомлення — `saveOtp()`, `checkOtp()`. У ER (Lab 1) такої сутності немає, є CONFIRMATION. Репозиторії не показували, з якими сутностями працюють | ER Lab 1 | Додано **AC-4**: назви за термінами ER, репозиторії з переліком сутностей. Таблицю «Учасники» доповнено колонкою «Дані (ER)» | ✅ ddc8c46 |
| 2 | У v1 S1 activation bar `AccountRepository` закривався в першій гілці `alt` (`AR-->>-TS: POSTED`), тож гілка FR-10 виглядала так, ніби репозиторій уже не працює | вимога лаби до activation bars | Додано **AC-5**. Return у гілках подано без деактивації, `deactivate AR` стоїть після `end` | ✅ 62c8edf |
| 3 | У v1 S3 був лише цикл невірних кодів. Рядка Examples S3/2 (код не введено 5 хв → EXPIRED) і FR-13 на діаграмі не було, а отже не було й ініціатора прострочення | Gherkin S3, FR-13 Lab 2 | Додано **AC-6**. У spec з'явився учасник ExpiryScheduler (кожні 30 с, що відповідає ≤ 60 с з FR-13). У S3 зовнішній `alt` S3/1 / S3/2 | ✅ cf7a2cb |

## Повторна перевірка
- **Учасники ↔ ER:** TransferService → TRANSFER; ConfirmationService/Repository → CONFIRMATION;
  LimitService → `dailyTransferLimit`, `spendingLimit`; AccountRepository → ACCOUNT, ACCOUNT_HOLDER, LEDGER_ENTRY;
  TransferRepository → TRANSFER, PAYEE; NotificationService → NOTIFICATION. CLIENT — це актор.
  Неприв'язаних учасників немає.
- **Кроки ↔ Gherkin:** S1 — 9 кроків Then/When відображено (AWAITING_CONFIRMATION → SMS → COMPLETED →
  баланс → push обом). S2 — 4 рядки Examples ↔ гілки `alt` / `par` / `opt`. S3 — 2 рядки ↔ `alt`.
- **EARS:** FR-01…FR-06, FR-08…FR-15 мають відповідні повідомлення. FR-07 (інваріант) на діаграмах не показано,
  як і в трасуванні Lab 2.
- **Activation:** TS, CS, AR, NS охоплюють увесь фрагмент. У циклі S3/1 деактивація стоїть після вкладеного `alt`.
