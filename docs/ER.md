# ER-диаграмма портала «Водить.РФ»

```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : creates
    APPLICATIONS ||--o| REVIEWS : has

    USERS {
        bigint id PK
        varchar username UK
        varchar email UK
        varchar full_name
        date birth_date
        varchar phone
        boolean is_staff
    }

    APPLICATIONS {
        bigint id PK
        bigint user_id FK
        varchar transport
        date start_date
        varchar payment
        varchar status
        datetime created_at
        datetime updated_at
    }

    REVIEWS {
        bigint id PK
        bigint application_id FK
        bigint user_id FK
        smallint rating
        text text
        datetime created_at
    }
```

## Описание сущностей

| Сущность | Назначение | Ключевые поля |
| --- | --- | --- |
| `USERS` | Зарегистрированные пользователи и администратор | `id`, `username` (уникальный), `email` (уникальный), `full_name`, `birth_date`, `phone`, `is_staff` |
| `APPLICATIONS` | Заявки на обучение | `id`, `user_id`, `transport`, `start_date`, `payment`, `status`, `created_at`, `updated_at` |
| `REVIEWS` | Отзывы о завершённом обучении | `id`, `application_id` (уникальный), `user_id`, `rating`, `text`, `created_at` |

## Связи и ограничения

- Один пользователь может создать много заявок; каждая заявка принадлежит одному пользователю (`FK user_id`).
- К одной заявке можно прикрепить не более одного отзыва (`OneToOne application_id`).
- Отзыв создаётся только владельцем заявки и только после смены статуса на «Обучение завершено».
- Статус заявки: `Новая`, `Идет обучение`, `Обучение завершено`. Значение по умолчанию — `Новая`.
- Вид транспорта: `Катер`, `Круизный лайнер`, `Яхта`.
- Способ оплаты: `Банковская карта`, `Наличные`, `Банковский перевод`.
- Индексы: `(status, -created_at)` для фильтрации заявок администратором и `(user, -created_at)` для истории пользователя.
