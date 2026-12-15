# Lab 2 — вимоги до UC-05 «Здійснити переказ за IBAN»

Функціональні вимоги записано в EARS і лише для сценаріїв S1–S3 з [transfer.feature](transfer.feature).
Назви сутностей, атрибутів і статусів взято з ER-моделі Lab 1.
Доба = календарна доба 00:00:00–23:59:59 за київським часом (Europe/Kyiv).

## Функціональні вимоги (EARS)

| ID | Тип EARS | Вимога |
|---|---|---|
| FR-01 | Event-driven | WHEN клієнт надсилає переказ (рахунок списання, IBAN отримувача, amount, purpose), the system SHALL створити TRANSFER зі status = CREATED і fee = 0,00, пов'язаний з CLIENT-ініціатором, ACCOUNT списання і PAYEE (знайденим серед збережених або новим з isSaved = false). |
| FR-02 | Unwanted behaviour | IF IBAN отримувача не належить рахунку банку зі status = ACTIVE, THEN the system SHALL встановити TRANSFER.status = REJECTED, rejectReason = RECIPIENT_ACCOUNT_INACTIVE і не виконувати перевірок FR-03/FR-04. |
| FR-03 | Event-driven | WHEN рахунок отримувача активний, the system SHALL перевірити (a) amount ≤ ACCOUNT.balance рахунку списання і (b) сума amount COMPLETED-переказів з рахунку за поточну добу + amount ≤ ACCOUNT.dailyTransferLimit. |
| FR-04 | Optional feature | WHERE ініціатор має для рахунку списання ACCOUNT_HOLDER.role = TRUSTEE, the system SHALL додатково перевірити: сума amount COMPLETED-переказів цього ініціатора з цього рахунку за поточну добу + amount ≤ ACCOUNT_HOLDER.spendingLimit. |
| FR-05 | Unwanted behaviour | IF хоча б одна перевірка FR-03/FR-04 не пройдена, THEN the system SHALL встановити TRANSFER.status = REJECTED з rejectReason першої непройденої перевірки в порядку INSUFFICIENT_FUNDS → DAILY_LIMIT_EXCEEDED → SPENDING_LIMIT_EXCEEDED, не створювати CONFIRMATION і не змінювати balance. |
| FR-06 | Event-driven | WHEN усі перевірки FR-03/FR-04 пройдено, the system SHALL створити CONFIRMATION (method = SMS_OTP, 6-значний код, attemptsLeft = 3, expiresAt = createdAt + 5 хв, зберігається лише codeHash), надіслати код SMS на CLIENT.phone і встановити TRANSFER.status = AWAITING_CONFIRMATION. |
| FR-07 | State-driven | WHILE TRANSFER.status = AWAITING_CONFIRMATION, the system SHALL відхиляти будь-яку зміну amount, PAYEE і рахунку списання цього переказу. |
| FR-08 | Event-driven | WHEN клієнт вводить код, хеш якого збігається з codeHash, до expiresAt, the system SHALL встановити CONFIRMATION.status = CONFIRMED і TRANSFER.status = PROCESSING. |
| FR-09 | Event-driven | WHEN TRANSFER.status стає PROCESSING, the system SHALL в одній атомарній транзакції повторно перевірити amount ≤ balance, створити LEDGER_ENTRY DEBIT на рахунку списання і LEDGER_ENTRY CREDIT на рахунку отримувача на amount, змінити balance обох рахунків і встановити TRANSFER.status = COMPLETED та completedAt. |
| FR-10 | Unwanted behaviour | IF під час FR-09 amount > balance рахунку списання, THEN the system SHALL встановити TRANSFER.status = REJECTED, rejectReason = INSUFFICIENT_FUNDS, не створюючи жодної LEDGER_ENTRY. |
| FR-11 | Event-driven | WHEN клієнт вводить невірний код при attemptsLeft > 1, the system SHALL зменшити attemptsLeft на 1 і показати клієнту кількість спроб, що лишилися. |
| FR-12 | Unwanted behaviour | IF клієнт вводить невірний код при attemptsLeft = 1, THEN the system SHALL встановити attemptsLeft = 0, CONFIRMATION.status = FAILED і TRANSFER.status = CANCELLED. |
| FR-13 | Unwanted behaviour | IF код не підтверджено до expiresAt, THEN the system SHALL не пізніше ніж через 60 с після expiresAt встановити CONFIRMATION.status = EXPIRED і TRANSFER.status = CANCELLED. |
| FR-14 | Event-driven | WHEN TRANSFER.status стає COMPLETED, the system SHALL створити й надіслати NOTIFICATION (channel = PUSH) ініціатору та кожному клієнту з role = OWNER рахунку отримувача. |
| FR-15 | Event-driven | WHEN TRANSFER.status стає REJECTED або CANCELLED, the system SHALL створити й надіслати ініціатору NOTIFICATION (channel = PUSH) з rejectReason або причиною скасування. |

## Нефункціональні вимоги (NFR)
NFR не трасуються і не наносяться на діаграму.

| ID | Категорія | Вимога (з числами й межами) |
|---|---|---|
| NFR-01 | Користувачі | Фізичні особи від 18 років. До 200 000 зареєстрованих клієнтів, до 5 000 одночасних сесій. |
| NFR-02 | Платформи | Мобільний клієнт для iOS 16+ та Android 10+ (API 29+). Екрани від 4,7″. Веб-версія поза обсягом. |
| NFR-03 | Навантаження | Пік до 50 нових переказів/с (10:00–20:00), у середньому 5/с. До 300 000 переказів на добу. |
| NFR-04 | Час відгуку | Під навантаженням NFR-03 на сервері: створення переказу з перевірками (FR-01…FR-06) p95 ≤ 1 с; підтвердження коду до COMPLETED (FR-08, FR-09) p95 ≤ 2 с, p99 ≤ 5 с. |
| NFR-05 | Доставка повідомлень | SMS з кодом доставлено клієнту протягом 10 с у 95 % випадків. Push передано провайдеру протягом 5 с після зміни статусу. |
| NFR-06 | Доступність | ≥ 99,9 % на місяць (≤ 43 хв непланового простою). Планові роботи лише 02:00–04:00, не частіше 2 разів на місяць. |
| NFR-07 | Безпека | TLS 1.2+. Вхід за PIN (4 цифри) або біометрією. Сесія завершується після 5 хв неактивності. OTP: 6 цифр, TTL 5 хв, 3 спроби, зберігається лише хеш (SHA-256 + сіль). Повний номер картки (PAN) не зберігається. |
| NFR-08 | Цілісність | Частково виконаний переказ неможливий. Σ DEBIT = Σ CREDIT для кожного COMPLETED-переказу. Гроші — десяткове число з 2 знаками після коми, без float. |
| NFR-09 | Зберігання й аудит | TRANSFER і LEDGER_ENTRY зберігаються ≥ 5 років. Усі зміни статусу журналюються з часом (мс) та ідентифікатором ініціатора. |
| NFR-10 | Мова й формат | Інтерфейс українською (основна) та англійською. Суми у форматі «1 234,56 ₴», дати ДД.ММ.РРРР, час за Europe/Kyiv. |
| NFR-11 | Технології | Мобільний клієнт — Flutter 3. Бекенд — Java 21 + Spring Boot 3. БД — PostgreSQL 16. Розгортання в одному регіоні (Україна). |

## Поза обсягом
| Що | Чому свідомо не робиться |
|---|---|
| Міжбанківські перекази (через СЕП НБУ) у сценаріях UC-05 | Асинхронний клірінг з окремим життєвим циклом. Вхідні міжбанківські зарахування показано лише як UC-11 (його ініціює платіжна система) |
| Переказ за номером картки (P2P) | Вимагає обробки повного PAN і відповідності PCI DSS. У моделі даних зберігається лише maskedPan |
| Валютні перекази та конвертація | Немає моделі курсів валют. Переказ лише між рахунками в однаковій валюті |
| Регулярні та відкладені платежі | Окремий UC з розкладом. Не потрібен для глибини UC-05 |
| Веб-версія та бек-офіс (фінмоніторинг, підтримка) | Інші користувачі й канали. Обсяг роботи — мобільний клієнт |
| Відкриття рахунку та KYC (деталізація UC-01) | UC показано на діаграмі, але сценарії не деталізуються |
