"""Опис історії рішень для кожної лаби: перша версія (v1) і три виправлення через spec.

Кожне виправлення — набір правок (файл, текст у фінальній версії, текст у v1). Відкат правок
відновлює попередні версії: v1 = фінал мінус fix3, fix2, fix1 (у такому порядку).
Тому тексти правок fix1 записано відносно стану, коли fix3 і fix2 уже відкочено.
"""

ALL = "all"  # замінити всі входження (інакше — рівно одне)


def lab1():
    sp, md = "spec.md", "model.mmd"
    fix1 = [
        (sp, "| ACCOUNT_HOLDER | право клієнта на рахунок (асоціативна) | role (OWNER / CO_OWNER / TRUSTEE), spendingLimit, grantedAt |\n", ""),
        (sp, """- Клієнт ↔ Рахунок — **багато-до-багатьох**: рахунок може мати власника, співвласника й довірених осіб,
  а клієнт — кілька рахунків. Зв'язок несе атрибути (role, spendingLimit, grantedAt), тому він
  моделюється асоціативною сутністю ACCOUNT_HOLDER: CLIENT 1 — 0..N ACCOUNT_HOLDER N..1 — 1 ACCOUNT;
  у рахунку завжди ≥ 1 запис доступу.
""", """- CLIENT 1 — 0..N ACCOUNT (клієнт володіє рахунками). Рахунок може мати співвласника й довірену особу
  з денним лімітом витрат.
"""),
        (sp, """- **AC-4** Немає сполучних таблиць; «багато-до-багатьох» з атрибутами — лише через асоціативну
  сутність (ACCOUNT_HOLDER), без атрибутів — прямим зв'язком.
""", ""),
        (md, """    ACCOUNT_HOLDER {
        string role "OWNER | CO_OWNER | TRUSTEE"
        decimal spendingLimit "денний ліміт, лише для TRUSTEE"
        datetime grantedAt
    }
""", ""),
        (md, """    CLIENT ||--o{ ACCOUNT_HOLDER : "має доступ як"
    ACCOUNT ||--|{ ACCOUNT_HOLDER : "доступний через"
""", """    CLIENT ||--o{ ACCOUNT : "володіє"
"""),
    ]
    fix2 = [
        (sp, "| TRANSFER | переказ коштів | transferId, amount, fee, purpose, status, rejectReason, createdAt, completedAt |",
             "| TRANSFER | переказ коштів | transferId, amount, currency, fee, purpose, sourceIban, recipientName, recipientIban, status, rejectReason, createdAt, completedAt |"),
        (sp, "payeeId, name, iban, isSaved |", "payeeId, name, iban, bankName, isSaved |"),
        (sp, """- TRANSFER: рівно один ініціатор (CLIENT), один рахунок списання (ACCOUNT), один отримувач (PAYEE).
  Валюта переказу = валюта рахунку списання; реквізити отримувача беруться з PAYEE.
""", """- TRANSFER: один ініціатор (CLIENT), один рахунок списання (ACCOUNT), один отримувач (PAYEE);
  переказ зберігає реквізити, як у квитанції: валюту, IBAN відправника, ім'я та IBAN отримувача.
"""),
        (sp, """- **AC-5** Модель у 3НФ: атрибут описує лише свою сутність; у TRANSFER немає IBAN/валюти рахунку
  списання та реквізитів отримувача; значення, що виводяться з інших (назва банку з IBAN), не зберігаються.
""", ""),
        (md, """        decimal amount "у валюті рахунку списання"
        decimal fee
        string purpose
""", """        decimal amount
        string currency
        decimal fee
        string purpose
        string sourceIban
        string recipientName
        string recipientIban
"""),
        (md, "        string iban\n        bool isSaved", "        string iban\n        string bankName\n        bool isSaved"),
    ]
    fix3 = [
        (sp, "| CARD | платіжна картка до рахунку | cardId, maskedPan, paymentSystem, expiryDate, type, status |",
             "| CARD | платіжна картка до рахунку | cardNumber, paymentSystem, expiryDate, type, status |"),
        (sp, "confirmationId, method, codeHash,", "confirmationId, method, code,"),
        (sp, """- **AC-6** Усі ідентифікатори — `uuid`, грошові суми — `decimal`; повний номер картки не зберігається
  (лише `maskedPan`), одноразовий код — лише як `codeHash`.
""", ""),
        (md, "        uuid transferId", "        int transferId"),
        (md, "        uuid entryId", "        int entryId"),
        (md, "        uuid cardId\n        string maskedPan \"лише **** 1234\"\n", "        string cardNumber\n"),
        (md, "        string codeHash\n", "        string code\n"),
    ]
    return dict(
        folder="lab1-er", branch="lab1-er", num=1,
        title="Lab 1: ER-модель банківського застосунку",
        fixes=[fix1, fix2, fix3],
        spec_files=["README.md", "spec.md"],
        model_files=["prompts.md", "model.mmd", "model.svg"],
        fix_files=["spec.md", "model.mmd", "model.svg"],
        msgs=dict(
            spec="Lab 1: опис домену і spec v1 — сутності, зв'язки, критерії AC-1..AC-3",
            model="Lab 1: ER-модель v1 (Mermaid erDiagram) за spec, рендер і промти до ШІ",
            audit="Lab 1: аудит моделі v1 проти spec — знайдено 3 розбіжності",
            fix1="Lab 1 spec: клієнт-рахунок — M:N через асоціативну ACCOUNT_HOLDER (AC-4), модель перегенеровано",
            fix2="Lab 1 spec: 3НФ — прибрано дублювання реквізитів у TRANSFER і bankName (AC-5), модель перегенеровано",
            fix3="Lab 1 spec: усі id — uuid, maskedPan і codeHash замість чутливих даних (AC-6), модель перегенеровано",
            adr="Lab 1: ADR-0001 — асоціативна сутність ACCOUNT_HOLDER",
            final="Lab 1: аудит закрито, DEFENSE.md",
        ),
    )


def lab2():
    sp, uc, ft, rq, tr = "spec.md", "usecase.mmd", "transfer.feature", "requirements.md", "traceability.md"
    fix3 = [
        (sp, """| Клієнт (абстрактний) | керувати своїми коштами й доступом | CLIENT |
| Власник рахунку ▷ Клієнт | розпоряджатися рахунком, надавати доступ | ACCOUNT_HOLDER.role = OWNER / CO_OWNER |
| Довірена особа ▷ Клієнт | витрачати кошти чужого рахунку в межах ліміту | ACCOUNT_HOLDER.role = TRUSTEE, spendingLimit |
""", "| Клієнт | керувати своїми коштами, переказувати гроші | CLIENT |\n"),
        (sp, "(лише власник,\ninclude UC-06)", "(include UC-06)"),
        (sp, "денний ліміт, ліміт довіреної особи, неактивний", "денний ліміт, неактивний"),
        (sp, """- **AC-6** Терміни сценаріїв і вимог збігаються з ER Lab 1 (PAYEE.iban, ACCOUNT_HOLDER.role/spendingLimit,
  TRANSFER.status, CONFIRMATION.status). Нових сутностей немає. Узагальнення акторів відповідає ролям ACCOUNT_HOLDER.
""", ""),
        (uc, """    Client["«actor»<br/><b>Клієнт</b><br/><i>абстрактний</i>"]
    Owner["«actor»<br/><b>Власник рахунку</b><br/>role = OWNER / CO_OWNER"]
    Trustee["«actor»<br/><b>Довірена особа</b><br/>role = TRUSTEE"]
""", """    Client["«actor»<br/><b>Клієнт</b>"]
"""),
        (uc, """
    Owner == "узагальнення ▷" ==> Client
    Trustee == "узагальнення ▷" ==> Client
""", ""),
        (uc, "    Owner --- UC09\n", "    Client --- UC09\n"),
        (uc, "    class Guest,Client,Owner,Trustee,PaySys actor;", "    class Guest,Client,PaySys actor;"),
        (ft, "# Терміни й статуси — з ER-моделі Lab 1 (TRANSFER.status, CONFIRMATION.status, ACCOUNT_HOLDER.role).\n", ""),
        (ft, "  As a клієнт банку (власник рахунку або довірена особа)\n", "  As a клієнт банку\n"),
        (ft, "  I want переказати кошти з доступного мені рахунку на рахунок іншого клієнта банку за IBAN\n",
             "  I want переказати кошти зі свого рахунку на картку іншого клієнта банку\n"),
        (ft, '    And вона має доступ до рахунку "UA213052990000026007233566001" у UAH з роллю "OWNER", якщо не вказано інше\n',
             '    And вона має рахунок "UA213052990000026007233566001" у UAH\n'),
        (ft, '    And рахунок отримувача "UA903052992990004149123456789" (клієнт "Петро") має статус "ACTIVE"\n',
             '    And картка отримувача "4149 **** **** 6789" (клієнт "Петро") активна\n'),
        (ft, '    When Олена вводить IBAN "UA903052992990004149123456789", суму',
             '    When Олена вводить номер картки "4149 4993 1234 6789", суму'),
        (ft, 'UAH на IBAN "UA903052992990004149123456789"', 'UAH на картку "4149 4993 1234 6789"'),
        (ft, '      | Олена має роль "TRUSTEE" зі spendingLimit 2 000,00 UAH                      | 3 000,00  | SPENDING_LIMIT_EXCEEDED    |\n', ""),
        (ft, '      | рахунок отримувача має статус "CLOSED"                                      |',
             '      | картку отримувача заблоковано                                               |'),
        (tr, "| FR-02 рахунок отримувача неактивний | UC-05 | | ✔ S2/4 | |", "| FR-02 рахунок отримувача неактивний | UC-05 | | ✔ S2/3 | |"),
        (tr, "| FR-04 ліміт довіреної особи | UC-05 | | ✔ S2/3 | |", "| FR-04 ліміт довіреної особи | UC-05 | — | — | — |"),
        (tr, "| FR-05 відхилення до коду | UC-05 | | ✔ S2/1–3 | |", "| FR-05 відхилення до коду | UC-05 | | ✔ S2/1–2 | |"),
        (tr, "**Вимоги, не покриті сценаріями (обґрунтування):**\n",
             "**Вимоги, не покриті сценаріями (обґрунтування):**\n- **FR-04** — сценарію для довіреної особи поки немає.\n"),
    ]
    fix2 = [
        (sp, """- **AC-5** EARS-вимоги однозначні й тестовані: одна реакція, конкретні статуси, числа й межі часу,
  без слів «швидко», «вчасно», «зручно». NFR мають числа з одиницями й межами.
""", ""),
        (rq, "Доба = календарна доба 00:00:00–23:59:59 за київським часом (Europe/Kyiv).\n", ""),
        (rq, "| FR-03 | Event-driven | WHEN рахунок отримувача активний, the system SHALL перевірити (a) amount ≤ ACCOUNT.balance рахунку списання і (b) сума amount COMPLETED-переказів з рахунку за поточну добу + amount ≤ ACCOUNT.dailyTransferLimit. |",
             "| FR-03 | Event-driven | WHEN рахунок отримувача активний, the system SHALL перевірити, що на рахунку достатньо коштів і денний ліміт не перевищено. |"),
        (rq, "the system SHALL створити CONFIRMATION (method = SMS_OTP, 6-значний код, attemptsLeft = 3, expiresAt = createdAt + 5 хв, зберігається лише codeHash), надіслати код SMS на CLIENT.phone",
             "the system SHALL створити CONFIRMATION, швидко надіслати клієнту код SMS"),
        (rq, "| FR-13 | Unwanted behaviour | IF код не підтверджено до expiresAt, THEN the system SHALL не пізніше ніж через 60 с після expiresAt встановити CONFIRMATION.status = EXPIRED і TRANSFER.status = CANCELLED. |",
             "| FR-13 | Unwanted behaviour | IF клієнт довго не вводить код, THEN the system SHALL через деякий час скасувати переказ. |"),
        (rq, "| NFR-04 | Час відгуку | Під навантаженням NFR-03 на сервері: створення переказу з перевірками (FR-01…FR-06) p95 ≤ 1 с; підтвердження коду до COMPLETED (FR-08, FR-09) p95 ≤ 2 с, p99 ≤ 5 с. |",
             "| NFR-04 | Час відгуку | Застосунок має працювати швидко, переказ — виконуватися майже миттєво. |"),
        (rq, "| NFR-06 | Доступність | ≥ 99,9 % на місяць (≤ 43 хв непланового простою). Планові роботи лише 02:00–04:00, не частіше 2 разів на місяць. |",
             "| NFR-06 | Доступність | Висока доступність сервісу, мінімум простоїв. |"),
    ]
    fix1 = [
        (sp, """SMS-шлюз і push-провайдер **не є акторами**: вони не мають власної цілі й не ініціюють взаємодію.
Це деталі реалізації, які з'являться лише в sequence-діаграмах (Lab 3) та архітектурі (Lab 5).
""", "Також у переказі беруть участь SMS-шлюз (надсилає код) і платіжна система.\n"),
        (sp, "| Платіжна система | зарахувати вхідний міжбанківський переказ (сама ініціює) | LEDGER_ENTRY CREDIT без TRANSFER |\n",
             "| Платіжна система | зарахувати вхідний міжбанківський переказ (сама ініціює) | LEDGER_ENTRY CREDIT без TRANSFER |\n| SMS-шлюз | доставити код підтвердження | CONFIRMATION |\n"),
        (sp, "**UC-05 Здійснити переказ за IBAN** (include UC-06, extend UC-07)", "**UC-05 Здійснити переказ за IBAN** (include UC-06, UC-13, extend UC-07)"),
        (sp, "UC-12 Завантажити квитанцію (extend UC-04).", "UC-12 Завантажити квитанцію (extend UC-04) · UC-13 Перевірити баланс і ліміти."),
        (sp, """- **AC-4** Актор — це роль людини або зовнішня система, що сама ініціює взаємодію. UC сформульовано як
  потребу актора («дієслово + результат»). Дії системи (перевірити ліміт, валідувати IBAN) не є UC.
""", ""),
        (uc, '    PaySys["«actor»<br/><b>Платіжна система</b><br/><i>зовнішня, ініціює зарахування</i>"]\n',
             '    PaySys["«actor»<br/><b>Платіжна система</b>"]\n    SmsGw["«actor»<br/><b>SMS-шлюз</b>"]\n'),
        (uc, '        UC11(["UC-11 Зарахувати вхідний міжбанківський переказ"])\n',
             '        UC11(["UC-11 Зарахувати вхідний міжбанківський переказ"])\n        UC13(["UC-13 Перевірити баланс і ліміти"])\n'),
        (uc, "    PaySys --- UC11\n", "    PaySys --- UC11\n    PaySys --- UC05\n    SmsGw --- UC06\n"),
        (uc, '    UC05 -. "«include»" .-> UC06\n', '    UC05 -. "«include»" .-> UC06\n    UC05 -. "«include»" .-> UC13\n'),
        (uc, "    class Guest,Client,PaySys actor;", "    class Guest,Client,PaySys,SmsGw actor;"),
    ]
    arts = ["usecase.mmd", "usecase.svg", "transfer.feature", "requirements.md", "traceability.md"]
    return dict(
        folder="lab2-requirements", branch="lab2-requirements", num=2,
        title="Lab 2: прецеденти, сценарії Gherkin, EARS/NFR, трасування",
        fixes=[fix1, fix2, fix3],
        spec_files=["spec.md"],
        model_files=["prompts.md"] + arts,
        fix_files=["spec.md"] + arts,
        msgs=dict(
            spec="Lab 2: spec v1 — актори, прецеденти, обраний UC-05, критерії AC-1..AC-3",
            model="Lab 2: UC-діаграма, Gherkin-сценарії S1–S3, EARS, NFR, «Поза обсягом», трасування (v1)",
            audit="Lab 2: аудит v1 — актори/UC, двозначність EARS/NFR, звірка з ER — 3 розбіжності",
            fix1="Lab 2 spec: актор = ініціатор, UC = потреба актора (AC-4) — прибрано SMS-шлюз і UC «Перевірити ліміти»",
            fix2="Lab 2 spec: однозначні EARS і NFR з числами, визначено добу Europe/Kyiv (AC-5)",
            fix3="Lab 2 spec: терміни = ER Lab 1 (AC-6) — переказ за IBAN, узагальнення акторів, сценарій TRUSTEE",
            adr="Lab 2: ADR-0002 — межі UC-05 (внутрішньобанківські перекази)",
            final="Lab 2: аудит закрито, DEFENSE.md",
        ),
    )


def lab3():
    sp = "spec.md"
    s1, s2, s3 = "seq-s1-success.mmd", "seq-s2-rejected.mmd", "seq-s3-cancelled.mmd"
    seqs = [s1, s2, s3]

    def s3_v1(text):
        """Перша версія S3: лише цикл невірних кодів, без гілки прострочення."""
        start = text.index("    alt S3/1 — тричі невірний код (FR-11, FR-12)\n")
        mid = text.index("    else S3/2 — код не введено протягом 5 хв (FR-13)\n")
        end = text.index("    end\n\n    activate NS\n") + len("    end\n")
        inner = text[start:mid].split("\n", 1)[1]
        inner = "\n".join(l[4:] if l.startswith("    ") else l for l in inner.split("\n"))
        return text[start:end], inner

    fix3 = [
        (sp, "| S3 скасовано: код не підтверджено | `seq-s3-cancelled.mmd` | `alt` S3/1 (`loop` спроб, вкладений `alt` FR-11/FR-12) / S3/2 (`loop` планувальника) |",
             "| S3 скасовано: код не підтверджено | `seq-s3-cancelled.mmd` | `loop` спроб, вкладений `alt` FR-11/FR-12 |"),
        (sp, "| ExpiryScheduler | кожні 30 с ініціює прострочення кодів (FR-13: ≤ 60 с) | — |\n", ""),
        (sp, "- **AC-6** Кожен рядок Examples зі сценарію Gherkin має свою гілку (`alt`/`opt`) на діаграмі цього сценарію.\n", ""),
        (s3, "(UC-05, рядки Examples S3/1–S3/2)", "(UC-05)"),
        (s3, "    participant SCH as ExpiryScheduler\n", ""),
        (s3, s3_v1, None),
    ]
    fix2 = [
        (sp, """- **AC-5** Activation bar учасника, що працює до й після фрагмента або в кількох гілках, починається
  до фрагмента й закінчується після нього, а не обривається в одній гілці.
""", ""),
        (s1, "        AR-->>TS: POSTED\n", "        AR-->>-TS: POSTED\n"),
        (s1, "    end\n    deactivate AR\n", "    end\n"),
    ]
    fix1 = [
        (sp, "| ConfirmationService | видає й перевіряє код | CONFIRMATION |", "| OtpService | видає й перевіряє одноразовий код (OTP) | — |"),
        (sp, "| ConfirmationRepository | доступ до CONFIRMATION | |", "| OtpRepository | зберігає коди | |"),
        (sp, "`verifyCode()`", "`checkOtp()`"),
        (sp, """- **AC-4** Учасники-сховища — це репозиторії сутностей ER з переліком сутностей у назві. Сервіси названо
  термінами ER (Confirmation, а не «Otp»). Учасників, яких не можна простежити до ER, сценарію або
  зовнішнього учасника, немає.
""", ""),
    ]
    for f in seqs:
        fix1 += [
            (f, "ConfirmationRepository<br/>(CONFIRMATION)", "OtpRepository", ALL),
            (f, "AccountRepository<br/>(ACCOUNT, ACCOUNT_HOLDER, LEDGER_ENTRY)", "AccountRepository", ALL),
            (f, "TransferRepository<br/>(TRANSFER, PAYEE)", "TransferRepository", ALL),
            (f, "NotificationService<br/>(NOTIFICATION)", "NotificationService", ALL),
            (f, "ConfirmationService", "OtpService", ALL),
            (f, "issueConfirmation(", "issueOtp(", ALL),
            (f, "saveConfirmation(CONFIRMATION ", "saveOtp(", ALL),
            (f, "findConfirmation(", "findOtp(", ALL),
            (f, "updateConfirmation(", "updateOtp(", ALL),
            (f, "verifyCode(", "checkOtp(", ALL),
            (f, "onConfirmationExpired(", "onOtpExpired(", ALL),
            (f, "confirmationId", "otpId", ALL),
            (f, "CONFIRMATION {", "OTP {", ALL),
            (f, "CONFIRMATION.status", "OTP.status", ALL),
            (f, "CONFIRMATION PENDING", "OTP PENDING", ALL),
        ]
    arts = [s1, "seq-s1-success.svg", s2, "seq-s2-rejected.svg", s3, "seq-s3-cancelled.svg"]
    return dict(
        folder="lab3-sequence", branch="lab3-sequence", num=3,
        title="Lab 3: sequence-діаграми сценаріїв UC-05",
        fixes=[fix1, fix2, fix3],
        spec_files=["spec.md"],
        model_files=["prompts.md"] + arts,
        fix_files=["spec.md"] + arts,
        msgs=dict(
            spec="Lab 3: spec v1 — сценарії UC-05, учасники, критерії AC-1..AC-3",
            model="Lab 3: sequence-діаграми S1–S3 (v1), рендери і промти до ШІ",
            audit="Lab 3: аудит v1 проти ER і Gherkin — 3 розбіжності",
            fix1="Lab 3 spec: учасники за сутностями ER — Confirmation замість Otp, репозиторії з сутностями (AC-4)",
            fix2="Lab 3 spec: activation bar охоплює весь фрагмент alt (AC-5) — AccountRepository у S1",
            fix3="Lab 3 spec: кожен рядок Examples — гілка (AC-6) — S3/2 прострочення коду, ExpiryScheduler",
            adr="Lab 3: ADR-0003 — асинхронні SMS/push і паралельні перевірки",
            final="Lab 3: аудит закрито, DEFENSE.md",
        ),
    )


def lab4():
    sp, pm = "spec.md", "process.mmd"
    fix3 = [
        (sp, "(FR-08, FR-11–FR-13),\nбаланс під час проведення (FR-09/FR-10).", "(FR-08, FR-11–FR-13)."),
        (sp, """- **AC-6** Множина збережених станів дорівнює `TRANSFER.status` з ER. Кожна гілка `alt`/`opt` sequence-діаграм Lab 3
  і кожне повідомлення між учасниками має відповідний перехід.
""", ""),
        (pm, '    state "PROCESSING" as PROCESSING\n', ""),
        (pm, "    state debitChoice <<choice>>\n", ""),
        (pm, "    codeChoice --> PROCESSING : [now < expiresAt і hash(code) = codeHash] / CONFIRMATION = CONFIRMED\n",
             "    codeChoice --> COMPLETED : [now < expiresAt і hash(code) = codeHash] / CONFIRMATION = CONFIRMED, LEDGER_ENTRY DEBIT + CREDIT\n"),
        (pm, """    PROCESSING --> debitChoice : executeTransfer() — атомарно
    debitChoice --> COMPLETED : [amount ≤ balance] / LEDGER_ENTRY DEBIT + CREDIT, completedAt
    debitChoice --> REJECTED : [amount > balance] / rollback, reason = INSUFFICIENT_FUNDS

""", ""),
        (pm, "    class CREATED,AWAITING_CONFIRMATION,PROCESSING persisted", "    class CREATED,AWAITING_CONFIRMATION persisted"),
    ]
    fix2 = [
        (sp, "- **AC-5** З паралельних гілок можна вийти лише через join. Рішення за їхніми результатами приймається після join.\n", ""),
        (pm, "    state checksChoice <<choice>>\n", ""),
        (pm, """    BalanceCheck --> checksJoin : OK або INSUFFICIENT_FUNDS
    DailyLimitCheck --> checksJoin : OK або DAILY_LIMIT_EXCEEDED
    HolderLimitCheck --> checksJoin : OK або SPENDING_LIMIT_EXCEEDED (лише TRUSTEE)
    checksJoin --> checksChoice

    checksChoice --> REJECTED : [хоча б одна перевірка не пройдена] / reason = перша за порядком FR-05
    checksChoice --> AWAITING_CONFIRMATION : [усі OK] / issueConfirmation() ✉ sendSms(code) → Клієнт
""", """    BalanceCheck --> REJECTED : [amount > balance] / INSUFFICIENT_FUNDS
    DailyLimitCheck --> REJECTED : [ліміт перевищено] / DAILY_LIMIT_EXCEEDED
    HolderLimitCheck --> REJECTED : [TRUSTEE, ліміт перевищено] / SPENDING_LIMIT_EXCEEDED
    BalanceCheck --> checksJoin : OK
    DailyLimitCheck --> checksJoin : OK
    HolderLimitCheck --> checksJoin : OK
    checksJoin --> AWAITING_CONFIRMATION : / issueConfirmation() ✉ sendSms(code) → Клієнт
"""),
    ]
    fix1 = [
        (sp, "| ExpiryScheduler | ініціює прострочення коду (кожні 30 с) |\n", ""),
        (sp, "| ✉ Повідомлення | Хто надсилає → хто приймає | Що далі | Без відповіді |\n|---|---|---|---|",
             "| ✉ Повідомлення | Хто надсилає → хто приймає | Що далі |\n|---|---|---|"),
        (sp, "| submitTransfer | Клієнт → система | CREATED | — (ініціює процес) |", "| submitTransfer | Клієнт → система | CREATED |"),
        (sp, "| sendSms(code) | система → Клієнт | очікування в AWAITING_CONFIRMATION | таймаут 5 хв → CANCELLED (EXPIRED) |",
             "| sendSms(code) | система → Клієнт | очікування в AWAITING_CONFIRMATION |"),
        (sp, "| confirmTransfer(code) | Клієнт → система | вибір за кодом | (відповідь на sendSms) |", "| confirmTransfer(code) | Клієнт → система | вибір за кодом |"),
        (sp, "| expireOverdue | ExpiryScheduler → система | CANCELLED | — (подія часу) |\n", ""),
        (sp, "| sendPush | система → ініціатор / власник отримувача | процес завершується без очікування | не впливає на статус (ADR-0003) |",
             "| sendPush | система → ініціатор / власник отримувача | процес завершується |"),
        (sp, "- **AC-4** Для кожного повідомлення, на яке процес чекає відповідь, є перехід за таймаутом (що робить процес без відповіді).\n", ""),
        (pm, "    AWAITING_CONFIRMATION --> CANCELLED : ✉ expireOverdue() від ExpiryScheduler [now ≥ expiresAt, відповіді немає] / CONFIRMATION = EXPIRED\n", ""),
        (pm, "    codeChoice --> CANCELLED : [now ≥ expiresAt] / CONFIRMATION = EXPIRED\n", ""),
        (pm, "[now < expiresAt і hash(code) = codeHash]", "[hash(code) = codeHash]"),
        (pm, "        Без відповіді: таймаут 5 хв,\n        ExpiryScheduler кожні 30 с.\n", ""),
    ]
    arts = ["process.mmd", "process.svg"]
    return dict(
        folder="lab4-process", branch="lab4-process", num=4,
        title="Lab 4: процес переказу — машина станів",
        fixes=[fix1, fix2, fix3],
        spec_files=["spec.md"],
        model_files=["prompts.md"] + arts,
        fix_files=["spec.md"] + arts,
        msgs=dict(
            spec="Lab 4: spec v1 — процес UC-05, ролі, повідомлення, обрана форма, критерії AC-1..AC-3",
            model="Lab 4: машина станів процесу переказу v1 (stateDiagram-v2), рендер і промти",
            audit="Lab 4: аудит v1 — переходи, досяжність, join, повідомлення — 3 розбіжності",
            fix1="Lab 4 spec: таймаут для кожного очікування відповіді (AC-4) — expireOverdue, guard expiresAt",
            fix2="Lab 4 spec: вихід з паралельних перевірок лише через join (AC-5) — рішення після join",
            fix3="Lab 4 spec: стани = TRANSFER.status, гілки sequence = переходи (AC-6) — PROCESSING і FR-10",
            adr="Lab 4: ADR-0004 — форма процесу: машина станів",
            final="Lab 4: аудит закрито, DEFENSE.md",
        ),
    )


def lab5():
    sp, cm = "spec.md", "components.mmd"
    fix3 = [
        (sp, "| Сервіси | ExpiryScheduler | — | IExpiry | FR-13; перехід `expireOverdue` (Lab 4) |\n", ""),
        (sp, "| Сервіси | ConfirmationService | IConfirmation, IExpiry |", "| Сервіси | ConfirmationService | IConfirmation |"),
        (sp, "- **AC-6** Кожна подія-ініціатор переходу в машині станів (Lab 4) має компонент-джерело.\n", ""),
        (cm, '            SCH["«component»<br/><b>ExpiryScheduler</b><br/>кожні 30 с, FR-13"]\n', ""),
        (cm, '            IExp(("IExpiry"))\n', ""),
        (cm, "    IExp --- CS\n", ""),
        (cm, "    SCH -.-> IExp\n", ""),
        (cm, "    class App,API,IN,AUTH,ACC,TS,LS,CS,SCH,NS,CLR,AR,TR,CR,NR comp", "    class App,API,IN,AUTH,ACC,TS,LS,CS,NS,CLR,AR,TR,CR,NR comp"),
        (cm, "IConf,IExp,INot", "IConf,INot"),
    ]
    fix2 = [
        (sp, "**Зовнішні інтеграції (поза межею):** SmsGateway (ISms), PushProvider FCM/APNs (IPush),\nПлатіжна система СЕП НБУ (викликає IPaymentInbound), BankID НБУ (IIdentity, OAuth 2.0, для UC-01).",
             "**Інтеграції:** SmsGateway, PushProvider, PaymentSystemClient (СЕП НБУ), BankID НБУ."),
        (sp, """- **AC-5** Межа системи: усередині лише власні компоненти. Зовнішні системи (учасники «зовнішня» в Lab 3,
  актор «Платіжна система» в Lab 2, BankID для UC-01) розташовано поза межею.
""", ""),
        (cm, """    subgraph EXT["Зовнішні системи (поза межею)"]
        SMS["«external»<br/><b>SmsGateway</b>"]
        PUSH["«external»<br/><b>PushProvider</b><br/>FCM / APNs"]
        PAY["«external»<br/><b>Платіжна система</b><br/>СЕП НБУ — актор UC-11"]
        IDP["«external»<br/><b>BankID НБУ</b><br/>Identity / OAuth 2.0"]
        ISms(("ISms"))
        IPush(("IPush"))
        IIdp(("IIdentity"))
    end
""", """    subgraph EXT["Зовнішні системи"]
        IDP["«external»<br/><b>BankID НБУ</b><br/>Identity / OAuth 2.0"]
        IIdp(("IIdentity"))
    end
"""),
        (cm, '            INot(("INotify"))\n',
             '            INot(("INotify"))\n            SMS["«component»<br/><b>SmsGateway</b>"]\n            PUSH["«component»<br/><b>PushProvider</b>"]\n            ISms(("ISms"))\n            IPush(("IPush"))\n'),
        (cm, '            IPayIn(("IPaymentInbound"))\n', '            IPayIn(("IPaymentInbound"))\n            PAY["«component»<br/><b>PaymentSystemClient</b>"]\n'),
        (cm, "    class SMS,PUSH,PAY,IDP ext", "    class IDP ext"),
        (cm, "    class App,API,IN,AUTH,ACC,TS,LS,CS,NS,CLR,AR,TR,CR,NR comp", "    class App,API,IN,AUTH,ACC,TS,LS,CS,NS,CLR,AR,TR,CR,NR,SMS,PUSH,PAY comp"),
    ]
    fix1 = [
        (sp, "| ILimitCheck, IConfirmation, INotify, IAccountStore, ITransferStore |", "| ILimitCheck, IConfirmation, INotify, IAccountStore, ITransferStore, ISms |"),
        (sp, "| IConfirmationStore, ISms, IConfirmationListener |", "| IConfirmationStore, IConfirmationListener |"),
        (sp, """- **AC-4** Кожна залежність відповідає повідомленню між учасниками в sequence (Lab 3) або UC/FR (Lab 2).
  Залежностей, яких немає в попередніх моделях, немає.
""", ""),
        (cm, "    CS -.-> ISms\n", "    TS -.-> ISms\n"),
    ]
    arts = ["components.mmd", "components.svg"]
    return dict(
        folder="lab5-architecture", branch="lab5-architecture", num=5,
        title="Lab 5: компонентна архітектура",
        fixes=[fix1, fix2, fix3],
        spec_files=["spec.md"],
        model_files=["prompts.md"] + arts,
        fix_files=["spec.md"] + arts,
        msgs=dict(
            spec="Lab 5: spec v1 — модулі, інтерфейси, інтеграції, критерії AC-1..AC-3",
            model="Lab 5: компонентна діаграма v1 (Mermaid), рендер і промти",
            audit="Lab 5: аудит v1 — трасування компонентів до Lab 1–4, межа системи — 3 розбіжності",
            fix1="Lab 5 spec: кожна залежність = повідомлення sequence (AC-4) — ISms лише в ConfirmationService",
            fix2="Lab 5 spec: чітка межа системи (AC-5) — SMS, Push, платіжна система поза межею",
            fix3="Lab 5 spec: кожна подія процесу має компонент-джерело (AC-6) — ExpiryScheduler / IExpiry",
            adr="Lab 5: ADR-0005 — модульний моноліт",
            final="Lab 5: аудит закрито, DEFENSE.md",
        ),
    )


LABS = [lab1(), lab2(), lab3(), lab4(), lab5()]
