# Lab 5 — аудит компонентної моделі

**Що перевірено:** перша версія `components.mmd` проти `spec.md` і всього ланцюга: ER (Lab 1), UC/EARS/NFR (Lab 2),
sequence (Lab 3), машина станів (Lab 4). Кожен компонент і кожну стрілку простежено назад.

**Правило виправлення:** спершу змінюється spec (критерій), потім модель перегенеровується.

## Топ-3 розбіжності

| # | Розбіжність | Проти чого | Виправлення через spec | Статус |
|---|---|---|---|---|
| 1 | У v1 TransferService мав required `ISms` і сам надсилав SMS. У sequence S1 (Lab 3) `sendSms` надсилає ConfirmationService. Залежність TS → SmsGateway не мала відповідника | sequence S1, ADR-0003 | Додано **AC-4**: кожна залежність = повідомлення в sequence. Колонку Required у таблиці модулів уточнено | ✅ 09537f0 |
| 2 | У v1 SmsGateway і PushProvider стояли всередині межі системи, у шарі «Сервіси». Платіжна система була показана компонентом, а не зовнішньою системою | Lab 2 (актори / не-актори), Lab 3 («зовнішня») | Додано **AC-5** і розділ «Зовнішні інтеграції (поза межею)» | ✅ 5fdd9d7 |
| 3 | У v1 не було ExpiryScheduler і інтерфейсу IExpiry. Перехід `AWAITING_CONFIRMATION → CANCELLED` за таймаутом (Lab 4) і гілка S3/2 (Lab 3) не мали джерела в архітектурі | Lab 4 (AC-4 таймаут), Lab 3 S3 | Додано **AC-6**: кожна подія переходу має компонент-джерело. Додано рядок ExpiryScheduler | ✅ 52b2763 |

## Повторна перевірка: трасування компонентів

| Компонент | ER (Lab 1) | UC / FR / NFR (Lab 2) | Sequence (Lab 3) | Процес (Lab 4) |
|---|---|---|---|---|
| MobileApp | — | NFR-02, NFR-10, NFR-11 | MobileApp | ✉ від Клієнта |
| TransferAPI / … | — | UC-05 (+ інші UC) | TransferAPI | `submitTransfer`, `confirmTransfer` |
| IncomingPaymentAdapter | LEDGER_ENTRY (CREDIT без TRANSFER) | UC-11 | — (UC не деталізовано) | — |
| AuthService | CLIENT, DEVICE | UC-01, UC-02, UC-10, NFR-07 | — | — |
| AccountService | ACCOUNT, ACCOUNT_HOLDER, CARD | UC-03, 04, 08, 09, 12 | — | — |
| TransferService | TRANSFER, PAYEE | UC-05, FR-01, 02, 05, 07, 09, 10 | TransferService | усі переходи статусів |
| LimitService | dailyTransferLimit, spendingLimit | FR-03b, FR-04 | LimitService | fork-гілки перевірок |
| ConfirmationService | CONFIRMATION | UC-06, FR-06, 08, 11–13 | ConfirmationService | AWAITING_CONFIRMATION, codeChoice |
| ExpiryScheduler | — | FR-13 | ExpiryScheduler | `expireOverdue` |
| NotificationService | NOTIFICATION, DEVICE.pushToken | FR-14, FR-15, NFR-05 | NotificationService | notifyFork, push після REJECTED/CANCELLED |
| *Repository ×5 | 10 сутностей ER, кожна рівно в одному сховищі | NFR-08, NFR-09 | AccountRepository, TransferRepository, ConfirmationRepository | — |
| Core Banking DB | усі сутності | NFR-08, 09, 11 | — | атомарність `executeTransfer` |

**Залежності ↔ повідомлення sequence:** TS→ILimitCheck (`checkDailyLimit`, `checkHolderLimit`), TS→IConfirmation
(`issueConfirmation`, `verifyCode`), CS→IConfirmationListener (`onConfirmationExpired`), CS→ISms (`sendSms`),
SCH→IExpiry (`expireOverdue`), TS→INotify (`publishStatusChanged`), NS→IPush (`sendPush`), TS/LS→IAccountStore,
ITransferStore (`findAccountByIban`, `getBalance`, `executeTransfer`, `sumCompletedToday`, `updateStatus`).
Разом 24 required-залежності: 14 відповідають повідомленням sequence (Lab 3), ще 10 мають джерело в UC/FR Lab 2 (UC-01/02/10 → AuthService, UC-03…12 → AccountService, UC-11 → IncomingPaymentAdapter, FR-14/15 → NS→INotificationStore, IClientStore). Залежностей без джерела немає.

**Межа системи:** усередині 15 власних компонентів і БД. Поза межею 4 зовнішні системи, кожна зі своїм інтерфейсом.
