"""Проверки правил собственного варианта."""

from pathlib import Path

import pytest

from .processing import parse_contact, parse_form, process_forms

SAMPLE = """1)
Фамилия: петрова
Имя: Анна
Пол: женский
Дата рождения: 29/2/2000
Номер телефона или email: 8 (927) 123-45-67
Город: г. Нижний Новгород"""


def test_normalization():
    assert parse_form(SAMPLE) == [
        "1",
        "Петрова",
        "Анна",
        "Ж",
        "2000-02-29",
        "79271234567",
        "",
        "Нижний Новгород",
    ]


@pytest.mark.parametrize(
    "old,new",
    [
        ("29/2/2000", "29/2/1900"),
        ("29/2/2000", "01-01.2000"),
        ("Имя:", "Фамилия:"),
        ("Анна", "Анна123"),
        ("1)", "0)"),
        ("женский", "жж"),
        ("Город:", "Адрес:"),
    ],
)
def test_bad_fields(old, new):
    with pytest.raises(ValueError):
        parse_form(SAMPLE.replace(old, new))


@pytest.mark.parametrize(
    "value", ["a..b@mail.ru", "x@-abc.ru", "+7 (123 789-01-23", "8123456789"]
)
def test_failed_contacts(value):
    with pytest.raises(ValueError):
        parse_contact(value)


def test_email_with_subdomain():
    assert parse_contact("A.b+1@Mail.Example.RU") == ("", "A.b+1@mail.example.ru")


def test_duplicate_number():
    valid, errors = process_forms(f"{SAMPLE}\n \n{SAMPLE}")
    assert len(valid) == 1
    assert errors == [["2", "1", "Повтор номера анкеты"]]


def test_all_forms_accounted_for():
    data = Path(__file__).with_name("data.txt").read_text(encoding="utf-8-sig")
    valid, errors = process_forms(data)
    assert len(valid) == 93
    assert [int(row[1]) for row in errors] == [50, 65, 69, 85, 87, 90, 91]
    assert {int(row[0]) for row in valid} | {int(row[1]) for row in errors} == set(
        range(1, 101)
    )
