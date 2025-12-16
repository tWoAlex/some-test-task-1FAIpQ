def validate_phone(value: str):
    """ Проверка корректности номера телефона """

    # Начинается с '+', как в типовом международном формате.
    if not value.startswith('+'):
        raise ValueError("Phone number should start with '+'")

    # Проверяем разрешённые символы
    allowed_separators = ' -'
    clean_number = '+'
    for char in value[1:]:
        if char.isdigit():
            clean_number += char
            continue
        if char in allowed_separators:
            continue
        raise ValueError(f"Phone number should not contain '{char}' symbol")

    # Согласно международным форматам, номер не бывает короче 10-и цифр
    if len(clean_number) < 11:
        raise ValueError("Phone number cannot be shorter than 10 digits")

    # Согласно международным форматам, номер не бывает длиннее 18-и цифр
    if len(clean_number) > 19:
        raise ValueError("Phone number cannot be shorter than 18 digits")
    return clean_number
