import streamlit as st
import requests

# Настройка страницы
st.set_page_config(
    page_title="Конвертер валют",
    page_icon="💵",
    layout="centered"
)

# Заголовок и описание
st.title("💵 Конвертер валют")
st.markdown("Конвертируйте суммы между различными валютами с актуальными курсами.")

# Функция для получения списка валют
@st.cache_data(ttl=3600)  # Кэшируем на 1 час
def get_currencies():
    try:
        response = requests.get("https://api.frankfurter.app/currencies")
        data = response.json()
        return sorted([f"{code} - {name}" for code, name in data.items()])
    except Exception as e:
        st.error(f"Ошибка загрузки списка валют: {e}")
        return []

# Функция для конвертации
@st.cache_data(ttl=1800)  # Кэшируем курсы на 30 минут
def convert_currency(amount, from_currency, to_currency):
    try:
        url = f"https://api.frankfurter.app/latest?amount={amount}&from={from_currency}&to={to_currency}"
        response = requests.get(url)
        data = response.json()
        if 'rates' in data and to_currency in data['rates']:
            converted_amount = data['rates'][to_currency]
            rate = converted_amount / amount
            return converted_amount, rate
        else:
            return None, None
    except Exception as e:
        st.error(f"Ошибка при конвертации: {e}")
        return None, None


# Получаем список валют
currencies = get_currencies()

# Разделяем код и название валюты
currency_codes = [item.split(" - ")[0] for item in currencies]
currency_names = [item.split(" - ")[1] for item in currencies]

# Интерфейс приложения
col1, col2 = st.columns(2)

with col1:
    from_currency = st.selectbox(
        "Из валюты:",
        options=currency_codes,
        index=currency_codes.index("USD") if "USD" in currency_codes else 0
    )

with col2:
    to_currency = st.selectbox(
        "В валюту:",
        options=currency_codes,
        index=currency_codes.index("EUR") if "EUR" in currency_codes else 1
    )

# Ввод суммы
amount = st.number_input(
    "Сумма для конвертации:",
    min_value=0.01,
    value=1.00,
    step=0.01,
    format="%.2f"
)

# Кнопка конвертации
if st.button("Конвертировать 🔄", type="primary"):
    with st.spinner("Выполняется конвертация..."):
        converted_amount, rate = convert_currency(amount, from_currency, to_currency)

        if converted_amount is not None:
            st.success("✅ Конвертация выполнена успешно!")

            # Отображаем результат
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Исходная сумма", f"{amount:.2f} {from_currency}")

            with col2:
                st.metric("Результат", f"{converted_amount:.2f} {to_currency}")

            with col3:
                st.metric("Курс", f"1 {from_currency} = {rate:.4f} {to_currency}")

            # Дополнительная информация
            st.info(
                f"**Детали конвертации:**\n"
                f"- Сумма: {amount:.2f} {from_currency}\n"
                f"- Курс: 1 {from_currency} = {rate:.4f} {to_currency}\n"
                f"- Результат: {converted_amount:.2f} {to_currency}"
            )
        else:
            st.error("Не удалось выполнить конвертацию. Проверьте выбранные валюты.")

# Информация о приложении
st.sidebar.header("О приложении")
st.sidebar.info(
    "Конвертер валют использует данные от Frankfurter API.\n"
    "Курсы обновляются в реальном времени.\n\n"
    "**Особенности:**\n"
    "- Поддержка более 30 валют\n"  # В оригинале на скрине опечатка "170" (API поддерживает около 30)
    "- Кэширование данных\n"
    "- Интуитивный интерфейс\n"
    "- Актуальные курсы"
)