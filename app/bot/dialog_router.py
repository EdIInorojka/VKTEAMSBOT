from app.bot.schemas import BotIncomingMessage, BotMenuItem, BotResponse, UserRole


USER_REQUESTS = [
    {
        "number": "REQ-1001",
        "status": "В работе",
        "deadline": "сегодня 18:00",
        "executor": "Петров П.П.",
        "description": "Проблема с доступом к отчету Продажи",
    },
    {
        "number": "REQ-1002",
        "status": "Новая",
        "deadline": "завтра 12:00",
        "executor": "не назначен",
        "description": "Уточнение роли доступа к отчету Остатки",
    },
]

SUPPORT_REQUESTS = [
    {
        "number": "REQ-2001",
        "status": "В работе",
        "deadline": "сегодня 15:00",
        "executor": "Вы",
        "description": "Настройка доступа к витрине КХД",
    },
    {
        "number": "REQ-2002",
        "status": "Новая",
        "deadline": "завтра 10:00",
        "executor": "Команда BI",
        "description": "Проверка паспорта отчета",
    },
]


class DialogRouterService:
    def detect_role(self, message: BotIncomingMessage) -> UserRole:
        if message.user.role in ("user", "support"):
            return message.user.role

        email = (message.user.email or "").lower()
        text = message.text.lower()

        if "support" in email or "специалист" in text:
            return "support"

        return "user"

    def get_menu(self, role: UserRole) -> list[BotMenuItem]:
        if role == "support":
            return [
                BotMenuItem(title="Назначенные заявки", command="/assigned_requests"),
                BotMenuItem(title="Найти заявку", command="/request REQ-2001"),
                BotMenuItem(title="Изменить статус", command="/change_status REQ-2001 completed"),
                BotMenuItem(title="Документы", command="/documents"),
                BotMenuItem(title="Доступ к отчету", command="/access Продажи"),
                BotMenuItem(title="Информация по отчету", command="/report Продажи"),
            ]

        return [
            BotMenuItem(title="Мои заявки", command="/my_requests"),
            BotMenuItem(title="Найти заявку", command="/request REQ-1001"),
            BotMenuItem(title="Доступ к отчету", command="/access Продажи"),
            BotMenuItem(title="Информация по отчету", command="/report Продажи"),
        ]

    def handle(self, message: BotIncomingMessage) -> BotResponse:
        role = self.detect_role(message)
        text = (message.text or message.command or "").strip()

        if not text or text in {"/start", "/menu"}:
            return BotResponse(
                text="Выберите действие:",
                menu=self.get_menu(role),
                role=role,
            )

        command, *args = text.split(maxsplit=1)
        command = command.lower()
        arg_text = args[0] if args else ""

        if command == "/my_requests":
            return self._my_requests(role)

        if command == "/assigned_requests":
            return self._assigned_requests(role)

        if command == "/request":
            return self._request_by_number(role, arg_text)

        if command == "/change_status":
            return self._change_status(role, arg_text)

        if command == "/documents":
            return self._documents(role)

        if command == "/access":
            return self._access_guide(role, arg_text)

        if command == "/report":
            return self._report_info(role, arg_text)

        return BotResponse(
            text=(
                "Команда не распознана.\n"
                "Используйте /menu, чтобы открыть список доступных действий."
            ),
            menu=self.get_menu(role),
            role=role,
            handled=False,
        )

    def _my_requests(self, role: UserRole) -> BotResponse:
        lines = ["Ваши заявки:"]
        for item in USER_REQUESTS:
            lines.append(
                f"{item['number']} — {item['status']}\n"
                f"Срок: {item['deadline']}\n"
                f"Исполнитель: {item['executor']}\n"
                f"{item['description']}"
            )
        return BotResponse(text="\n\n".join(lines), role=role)

    def _assigned_requests(self, role: UserRole) -> BotResponse:
        if role != "support":
            return BotResponse(text="Раздел назначенных заявок доступен только специалисту техподдержки.", role=role)

        lines = ["Назначенные заявки:"]
        for item in SUPPORT_REQUESTS:
            lines.append(
                f"{item['number']} — {item['status']}\n"
                f"Срок: {item['deadline']}\n"
                f"Исполнитель: {item['executor']}\n"
                f"{item['description']}"
            )
        return BotResponse(text="\n\n".join(lines), role=role)

    def _request_by_number(self, role: UserRole, number: str) -> BotResponse:
        number = number.strip().upper()

        available = USER_REQUESTS + (SUPPORT_REQUESTS if role == "support" else [])
        found = next((item for item in available if item["number"].upper() == number), None)

        if not found:
            return BotResponse(text=f"Заявка {number or '<номер не указан>'} не найдена или недоступна.", role=role)

        return BotResponse(
            text=(
                f"Заявка {found['number']}\n"
                f"Статус: {found['status']}\n"
                f"Срок: {found['deadline']}\n"
                f"Исполнитель: {found['executor']}\n"
                f"Описание: {found['description']}"
            ),
            role=role,
        )

    def _change_status(self, role: UserRole, arg_text: str) -> BotResponse:
        if role != "support":
            return BotResponse(text="Изменение статуса доступно только специалисту техподдержки.", role=role)

        parts = arg_text.split()
        if len(parts) < 2:
            return BotResponse(
                text="Укажите номер заявки и новый статус. Пример: /change_status REQ-2001 completed",
                role=role,
            )

        number, status = parts[0], parts[1]
        return BotResponse(
            text=(
                f"Статус заявки {number.upper()} изменен на {status}.\n"
                "Пока это заглушка без сохранения в БД."
            ),
            role=role,
        )

    def _documents(self, role: UserRole) -> BotResponse:
        if role != "support":
            return BotResponse(text="Нормативные документы доступны только специалисту техподдержки.", role=role)

        return BotResponse(
            text=(
                "Документы:\n"
                "1. Регламент обработки заявок — https://example.local/docs/reglament\n"
                "2. Инструкция по ролям доступа — https://example.local/docs/access-roles\n"
                "3. Паспорт отчета Продажи — https://example.local/docs/sales-passport"
            ),
            role=role,
        )

    def _access_guide(self, role: UserRole, report_name: str) -> BotResponse:
        report_name = report_name.strip() or "Продажи"
        return BotResponse(
            text=(
                f"Доступ к отчету: {report_name}\n"
                "Необходимая роль: BI_VIEWER_SALES\n"
                "Система оформления: портал доступа КХД\n"
                "Инструкция: создать заявку на роль BI_VIEWER_SALES и указать id рабочей книги WB-SALES-001."
            ),
            role=role,
        )

    def _report_info(self, role: UserRole, report_name: str) -> BotResponse:
        report_name = report_name.strip() or "Продажи"
        return BotResponse(
            text=(
                f"Отчет: {report_name}\n"
                "Описание: аналитический отчет по продажам.\n"
                "id рабочей книги: WB-SALES-001\n"
                "Паспорт: https://example.local/reports/sales/passport\n"
                "Спецификация: https://example.local/reports/sales/spec\n"
                "Срок обновления: ежедневно до 09:00."
            ),
            role=role,
        )
