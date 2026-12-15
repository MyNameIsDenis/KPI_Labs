# Lab 3 — spec: взаємодія всередині системи для UC-05

## Намір
Показати, що відбувається всередині системи в кожному сценарії **UC-05 «Здійснити переказ за IBAN»**
(Lab 2): хто з ким обмінюється повідомленнями, у якому порядку, з якими розгалуженнями й циклами.
Тут описано лише учасників і кроки цих сценаріїв, а не всю систему.

## Сценарії (з `lab2-requirements/transfer.feature`)
| Сценарій | Діаграма | Рядки Examples → гілки |
|---|---|---|
| S1 успішний переказ з SMS-кодом | `seq-s1-success.mmd` | `alt` FR-09 / FR-10 (гонка балансу), `par` перевірок і push |
| S2 відхилено до коду | `seq-s2-rejected.mmd` | `alt` S2/4 (неактивний отримувач) / решта; `par` перевірок; `opt` TRUSTEE (S2/3) |
| S3 скасовано: код не підтверджено | `seq-s3-cancelled.mmd` | `loop` спроб, вкладений `alt` FR-11/FR-12 |

## Учасники
| Учасник | Роль | Дані (ER Lab 1) |
|---|---|---|
| Клієнт | актор UC-05 (власник або довірена особа) | CLIENT |
| MobileApp | клієнтський застосунок | — |
| TransferAPI | REST-вхід: `submitTransfer`, `confirmTransfer` | — |
| TransferService | оркеструє переказ, змінює TRANSFER.status | TRANSFER |
| LimitService | денний ліміт рахунку та ліміт довіреної особи | ACCOUNT.dailyTransferLimit, ACCOUNT_HOLDER.spendingLimit |
| ConfirmationService | видає й перевіряє код | CONFIRMATION |
| NotificationService | створює й надсилає сповіщення | NOTIFICATION |
| AccountRepository | доступ до ACCOUNT, ACCOUNT_HOLDER, LEDGER_ENTRY | |
| TransferRepository | доступ до TRANSFER, PAYEE | |
| ConfirmationRepository | доступ до CONFIRMATION | |
| SmsGateway, PushProvider | зовнішні учасники, не актори UC (Lab 2, AC-4) | — |

## Критерії прийняття
- **AC-1** Кожен сценарій S1–S3 має окрему діаграму. У кожній є ≥ 1 фрагмент `alt`/`opt`/`loop`, а загалом є `par`.
- **AC-2** Кроки збігаються з Gherkin і EARS Lab 2. Статуси й причини взято дослівно з ER.
  Повідомлення називаються реалістичними викликами (`createTransfer()`, `verifyCode()`).
  Синхронні виклики мають return. Асинхронні (`-)`) — це SMS, push і події.
- **AC-3** Рендери `*.svg` згенеровано з `*.mmd` без ручного редагування.
- **AC-4** Учасники-сховища — це репозиторії сутностей ER з переліком сутностей у назві. Сервіси названо
  термінами ER (Confirmation, а не «Otp»). Учасників, яких не можна простежити до ER, сценарію або
  зовнішнього учасника, немає.
