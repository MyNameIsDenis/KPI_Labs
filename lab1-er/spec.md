# Lab 1 — spec: модель даних банківського застосунку

## Намір
Описати дані мобільного банківського застосунку для фізичних осіб, достатні для: доступу до рахунків
(зокрема спільних і довірених), керування картками, переказів коштів із підтвердженням кодом і сповіщень.
Це перша ланка ланцюга «дані → вимоги → взаємодія → процес → архітектура»; наступні роботи
використовують назви сутностей і атрибутів саме з цього документа.

## Сутності (словами)
| Сутність | Що це | Атрибути |
|---|---|---|
| CLIENT | фізична особа — клієнт банку | clientId, fullName, taxId, phone, email, birthDate, status, registeredAt |
| DEVICE | зареєстрований пристрій клієнта | deviceId, platform, model, pushToken, isTrusted, registeredAt |
| ACCOUNT | банківський рахунок | accountId, iban, currency, balance, dailyTransferLimit, type, status, openedAt |
| ACCOUNT_HOLDER | право клієнта на рахунок (асоціативна) | role (OWNER / CO_OWNER / TRUSTEE), spendingLimit, grantedAt |
| CARD | платіжна картка до рахунку | cardId, maskedPan, paymentSystem, expiryDate, type, status |
| PAYEE | реквізити отримувача переказу | payeeId, name, iban, isSaved |
| TRANSFER | переказ коштів | transferId, amount, fee, purpose, status, rejectReason, createdAt, completedAt |
| CONFIRMATION | підтвердження переказу одноразовим кодом | confirmationId, method, codeHash, attemptsLeft, status, createdAt, expiresAt |
| LEDGER_ENTRY | проводка (рух коштів по рахунку) | entryId, direction, amount, postedAt |
| NOTIFICATION | сповіщення клієнту | notificationId, channel, text, status, sentAt |

## Зв'язки й кардинальності
- Клієнт ↔ Рахунок — **багато-до-багатьох**: рахунок може мати власника, співвласника й довірених осіб,
  а клієнт — кілька рахунків. Зв'язок несе атрибути (role, spendingLimit, grantedAt), тому він
  моделюється асоціативною сутністю ACCOUNT_HOLDER: CLIENT 1 — 0..N ACCOUNT_HOLDER N..1 — 1 ACCOUNT;
  у рахунку завжди ≥ 1 запис доступу.
- CLIENT 1 — 0..N DEVICE; CLIENT 1 — 0..N PAYEE (збережені та разові отримувачі).
- ACCOUNT 1 — 0..N CARD; CLIENT 1 — 0..N CARD (держатель).
- TRANSFER: рівно один ініціатор (CLIENT), один рахунок списання (ACCOUNT), один отримувач (PAYEE).
  Валюта переказу = валюта рахунку списання; реквізити отримувача беруться з PAYEE.
- TRANSFER 1 — 0..N CONFIRMATION (повторне надсилання коду створює нове підтвердження).
- ACCOUNT 1 — 0..N LEDGER_ENTRY; TRANSFER 0..1 — 0..N LEDGER_ENTRY (вхідне міжбанківське зарахування
  проводиться без TRANSFER; відхилений переказ не має проводок).
- CLIENT 1 — 0..N NOTIFICATION; TRANSFER 0..1 — 0..N NOTIFICATION.

## Критерії прийняття
- **AC-1** Кожна сутність і атрибут зі spec є в `model.mmd` і навпаки; назви збігаються дослівно.
- **AC-2** Кардинальності в `model.mmd` збігаються з розділом «Зв'язки й кардинальності».
- **AC-3** `model.svg` згенеровано з `model.mmd` (`#TOOLS/render.py`), без ручного редагування.
- **AC-4** Немає сполучних таблиць; «багато-до-багатьох» з атрибутами — лише через асоціативну
  сутність (ACCOUNT_HOLDER), без атрибутів — прямим зв'язком.
- **AC-5** Модель у 3НФ: атрибут описує лише свою сутність; у TRANSFER немає IBAN/валюти рахунку
  списання та реквізитів отримувача; значення, що виводяться з інших (назва банку з IBAN), не зберігаються.
- **AC-6** Усі ідентифікатори — `uuid`, грошові суми — `decimal`; повний номер картки не зберігається
  (лише `maskedPan`), одноразовий код — лише як `codeHash`.
