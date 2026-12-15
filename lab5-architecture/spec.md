# Lab 5 — spec: архітектура (компоненти, інтерфейси, межі)

## Намір
Побудувати компонентну модель банківського застосунку, яка завершує ланцюг Lab 1–4. Кожен компонент і
кожна залежність має походити з попередніх моделей: даних (ER), вимог (UC/EARS/NFR), взаємодії (sequence)
і процесу (машина станів). Межа системи має бути чіткою, а зовнішні інтеграції — за нею.

## Модулі
| Шар | Компонент | Provided | Required | Джерело в ланцюгу |
|---|---|---|---|---|
| UI | MobileApp (Flutter 3) | — | IRestApi | NFR-02, NFR-11; учасник MobileApp (Lab 3) |
| API | TransferAPI / AccountAPI / AuthAPI | IRestApi | IAuth, IAccountQuery, ITransfer | учасник TransferAPI (Lab 3); UC-01…UC-12 |
| API | IncomingPaymentAdapter | IPaymentInbound | IAccountStore, INotify | UC-11 (актор «Платіжна система», Lab 2) |
| Сервіси | AuthService | IAuth | IClientStore, IIdentity | UC-01, UC-02, UC-10; CLIENT, DEVICE |
| Сервіси | AccountService | IAccountQuery | IAccountStore | UC-03, 04, 08, 09, 12 |
| Сервіси | TransferService | ITransfer, IConfirmationListener | ILimitCheck, IConfirmation, INotify, IAccountStore, ITransferStore | UC-05; учасник TS (Lab 3); переходи статусів (Lab 4) |
| Сервіси | LimitService | ILimitCheck | IAccountStore, ITransferStore | FR-03b, FR-04; fork-гілки перевірок (Lab 4) |
| Сервіси | ConfirmationService | IConfirmation, IExpiry | IConfirmationStore, ISms, IConfirmationListener | UC-06; CONFIRMATION |
| Сервіси | ExpiryScheduler | — | IExpiry | FR-13; перехід `expireOverdue` (Lab 4) |
| Сервіси | NotificationService | INotify | INotificationStore, IClientStore, IPush | FR-14, FR-15; NOTIFICATION; `DEVICE.pushToken` |
| Data Access | ClientRepository / AccountRepository / TransferRepository / ConfirmationRepository / NotificationRepository | I…Store | БД | сутності ER (по одному сховищу на групу сутностей) |
| БД | Core Banking DB (PostgreSQL 16) | — | — | NFR-08, NFR-09, NFR-11 |

**Зовнішні інтеграції (поза межею):** SmsGateway (ISms), PushProvider FCM/APNs (IPush),
Платіжна система СЕП НБУ (викликає IPaymentInbound), BankID НБУ (IIdentity, OAuth 2.0, для UC-01).

## Критерії прийняття
- **AC-1** Шари UI / API / Сервіси / Data Access / БД показано в `components.mmd`. Рендер `components.svg` згенеровано без ручного редагування.
- **AC-2** У кожного компонента визначено provided- і required-інтерфейси. Залежності йдуть лише через інтерфейси
  (пунктирна стрілка до інтерфейсу), прямих стрілок «компонент → компонент» немає (крім доступу до БД).
- **AC-3** Кожен компонент трасується щонайменше до однієї попередньої моделі (таблиця в audit.md).
  Компонентів без джерела немає.
- **AC-4** Кожна залежність відповідає повідомленню між учасниками в sequence (Lab 3) або UC/FR (Lab 2).
  Залежностей, яких немає в попередніх моделях, немає.
- **AC-5** Межа системи: усередині лише власні компоненти. Зовнішні системи (учасники «зовнішня» в Lab 3,
  актор «Платіжна система» в Lab 2, BankID для UC-01) розташовано поза межею.
- **AC-6** Кожна подія-ініціатор переходу в машині станів (Lab 4) має компонент-джерело.
