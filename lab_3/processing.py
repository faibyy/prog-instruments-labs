import re
from datetime import date

NAME = r"[А-Яа-яЁё]+(?:-[А-Яа-яЁё]+)*"
CITY = r"(?:г\.\s*)?([А-Яа-яЁё]+(?:[ -][А-Яа-яЁё]+)*)"
PHONE = r"(?:\+7|8) ?(?:\([0-9]{3}\)|[0-9]{3}) ?[0-9]{3}([- ]?)[0-9]{2}\1[0-9]{2}"
EMAIL = (
    r"[a-z0-9_+-]+(?:\.[a-z0-9_+-]+)*@"
    r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}"
)


def parse_date(value: str) -> str:
    """Проверка даты рождения и преобразование в формат ГГГГ-ММ-ДД."""
    match = re.fullmatch(r"([0-9]{1,2})([-./ ])([0-9]{1,2})\2([0-9]{4})", value)
    if not match:
        raise ValueError("Неверный формат даты рождения")

    day, _, month, year = match.groups()
    try:
        birthday = date(int(year), int(month), int(day))
    except ValueError as e:
        raise ValueError("Несуществующая календарная дата") from e

    return birthday.isoformat()


def parse_contact(value: str) -> tuple[str, str]:
    """Возвращает телефон и почту для записи в разные столбцы."""
    if re.fullmatch(PHONE, value):
        digits = re.sub(r"\D", "", value)
        return "7" + digits[1:], ""

    if re.fullmatch(EMAIL, value, re.IGNORECASE | re.ASCII):
        name, domain = value.split("@")
        return "", name + "@" + domain.lower()

    raise ValueError("Некорректный телефон или email")


def get_fields(lines: list[str]) -> dict[str, str]:
    """Получение значений полей анкеты."""
    fields = {}
    labels = (
        "Фамилия",
        "Имя",
        "Пол",
        "Дата рождения",
        "Номер телефона или email",
        "Город",
    )

    for line in lines:
        match = re.fullmatch(r"([^:]+):\s*(.*)", line.strip())
        if not match:
            raise ValueError("Ошибка в строке анкеты")

        key = match.group(1).strip()
        if key not in labels:
            raise ValueError(f"Неизвестное поле «{key}»")
        if key in fields:
            raise ValueError(f"Повтор поля «{key}»")
        fields[key] = match.group(2).strip()

    for key in labels:
        if not fields.get(key):
            raise ValueError(f"Не заполнено поле «{key}»")

    return fields


def parse_form(form_text: str) -> list[str]:
    """Преобразование одной анкеты в строку таблицы."""
    lines = form_text.strip().splitlines()
    if not lines or not re.fullmatch(r"[1-9][0-9]*\)", lines[0]):
        raise ValueError("Некорректный номер анкеты")

    number = lines[0][:-1]
    fields = get_fields(lines[1:])

    for key in ("Фамилия", "Имя"):
        if not re.fullmatch(NAME, fields[key]):
            raise ValueError(f"Проверьте поле «{key}»")

    sex = fields["Пол"].lower()
    if not re.fullmatch(r"ж(?:енский)?|м(?:ужской)?", sex):
        raise ValueError("Некорректно указан пол")

    birthday = parse_date(fields["Дата рождения"])
    phone, email = parse_contact(fields["Номер телефона или email"])
    city = re.fullmatch(CITY, fields["Город"], re.IGNORECASE)
    if not city:
        raise ValueError("Некорректное название города")

    return [
        number,
        fields["Фамилия"].title(),
        fields["Имя"].title(),
        sex[0].upper(),
        birthday,
        phone,
        email,
        city.group(1),
    ]


def process_forms(content: str) -> tuple[list[list[str]], list[list[str]]]:
    """Разделяет анкеты на корректные и анкеты с ошибками."""
    if not content.strip():
        raise ValueError("Файл пуст")

    forms = re.split(r"\n(?:[ \t]*\n)+", content.strip())
    valid_forms = []
    errors = []
    numbers = set()

    for i, form_text in enumerate(forms, start=1):
        try:
            row = parse_form(form_text)
            if row[0] in numbers:
                raise ValueError("Повтор номера анкеты")
        except ValueError as e:
            first_line = form_text.strip().splitlines()[0]
            number = first_line.removesuffix(")")
            if not first_line.endswith(")") or not number.isdecimal():
                number = ""
            errors.append([str(i), number, str(e)])
            continue

        numbers.add(row[0])
        valid_forms.append(row)

    return valid_forms, errors
