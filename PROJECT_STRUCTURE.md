# InterSphere — полная карта проекта

> Документ создан по исходникам GitHub: **IDEA-rom-RK/test**, ветка **master**. Снимок структуры и реализации — 18 декабря 2026 года. Это технический путеводитель для разработчика/ИИ, который впервые знакомится с проектом. Описывается то, что найдено в репозитории, а не предполагаемая или будущая функциональность.

## 1. Что это за проект

**InterSphere** — веб-сайт для поиска людей с похожими интересами, знакомства и формирования дружеских связей. Участник создаёт аккаунт, оформляет профиль, указывает интересы и цели общения, находит других участников по никнейму и интересам, отправляет заявки в друзья и после принятия получает доступ к указанным ими контактам.

Ключевые пользовательские сценарии:

1. Гость знакомится с проектом на главной странице.
2. Регистрируется или входит в аккаунт.
3. Заполняет профиль: аватар, описание, интересы, цели общения, критерии и социальные контакты.
4. Ищет участников по никнейму и/или выбранным интересам.
5. Открывает публичный профиль найденного человека.
6. Отправляет заявку в друзья; второй участник принимает или отклоняет её.
7. После принятия заявки участники видят социальные контакты друг друга.
8. Участник может отменить исходящую заявку или удалить уже существующего друга.
9. При необходимости пользователь восстанавливает пароль по электронной почте.

## 2. Технологии и окружение

| Часть | Используемое решение |
|---|---|
| Backend | Python, Django 6.1.1 |
| Frontend | Django Templates, HTML |
| Стили | CSS, файл main/static/CSS/style.css |
| Клиентская логика | Vanilla JavaScript, файл main/static/CSS/javascript.js |
| База данных | PostgreSQL, подключение к Supabase |
| Хранение аватаров | Supabase Storage, bucket avatars |
| Почта | SMTP Gmail |
| Hosting | Render |
| Static files в production | WhiteNoise |
| Зависимости | requirements.txt |

Настройки Django находятся в config/settings.py. Конфигурация базы данных и внешних сервисов читается из переменных окружения. Важные имена переменных: DJANGO_SECRET_KEY, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, SUPABASE_URL, SUPABASE_SECRET_KEY, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, DEFAULT_FROM_EMAIL. Значения секретов в этот документ не включены — не передавать их сторонним ИИ и не публиковать.

В текущем проверенном settings.py:
- Django использует PostgreSQL backend и sslmode=require.
- SUPABASE_STORAGE_BUCKET задан как avatars.
- Язык — ru-ru; TIME_ZONE — UTC; USE_TZ=True.
- Почтовый backend — SMTP Gmail, порт 587, TLS.
- Static root — staticfiles, подключён WhiteNoise.
- DEBUG в репозитории сейчас True. Это нужно проверить и исправить для production, не полагаясь на локальную конфигурацию.
- ALLOWED_HOSTS содержит test-0nta.onrender.com, localhost и 127.0.0.1.

## 3. Дерево репозитория

Структура, собранная по GitHub-файлам:

\`\`\`text
test/
├── manage.py
├── requirements.txt
├── .gitignore
├── db.sqlite3                 # присутствует в репозитории; проверить, должен ли храниться в Git
├── test.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py            # конфигурация Django, БД, email, static, Supabase
│   ├── urls.py                # корневые маршруты
│   ├── asgi.py
│   └── wsgi.py
│
└── main/
    ├── __init__.py
    ├── admin.py
    ├── apps.py                # MainConfig, регистрация сигналов
    ├── context_processors.py  # аватар в шапке, счётчик входящих заявок
    ├── forms.py               # регистрация и вход
    ├── models.py              # Profile, FriendRequest
    ├── signals.py             # автоматическое создание Profile
    ├── storage.py             # Supabase Storage: upload и signed URL
    ├── validators.py          # дополнительная проверка сложности пароля
    ├── views.py               # логика страниц, поиска, дружбы
    ├── urls.py                # URL приложения
    ├── tests.py
    │
    ├── migrations/
    │   ├── 0001_initial.py
    │   ├── 0002_profile_other_interests.py
    │   ├── 0003_alter_profile_avatar.py
    │   ├── 0004_alter_profile_avatar.py
    │   ├── 0005_friendrequest.py
    │   ├── 0006_profile_social_link_profile_social_network.py
    │   ├── 0007_profile_social_links.py
    │   ├── 0008_migrate_social_links.py
    │   └── __init__.py
    │
    ├── templates/
    │   ├── base.html
    │   ├── HBase.html
    │   ├── auth_base.html
    │   ├── Register.html
    │   ├── log.html
    │   ├── profile.html
    │   ├── userprofile.html
    │   ├── searching.html
    │   ├── friends.html
    │   ├── password_reset.html
    │   ├── password_reset_done.html
    │   ├── password_reset_confirm.html
    │   ├── password_reset_complete.html
    │   ├── password_reset_email.html
    │   └── password_reset_subject.txt
    │
    └── static/
        └── CSS/
            ├── style.css
            ├── javascript.js
            └── images/
                ├── Prewiu.jpg
                └── Zombatar_1.jpg
\`\`\`

Примечание: главная страница ссылается на CSS/images/3.jpg, но этого файла среди проверенных файлов GitHub не обнаружено. Возможно, третий слайд сейчас отображается без изображения. Проверь наличие файла и актуальность ссылок.

## 4. Общая навигация

### 4.1 Общая оболочка — base.html

Почти все страницы используют base.html как основной шаблон. В нём находятся:

- HTML-каркас, язык ru, viewport.
- Подключение общего CSS и JS (javascript.js подключается с defer).
- Верхняя панель сайта site-header.
- Кнопка-бургер с id site-menu-toggle (фактический id кнопки: menu-toggle).
- Кнопка/ссылка на собственный профиль с аватаром для вошедшего пользователя; для гостя — иконка входа.
- Логотип InterSphere со ссылкой на главную.
- Основная навигация site-menu.
- Контейнер main с Django block content.
- Footer InterSphere © 2026.
- Общее модальное окно подтверждения удаления из друзей (confirm-overlay).

Пункты меню:

| Пункт | Гость | Авторизованный | Назначение |
|---|---:|---:|---|
| Главная | Да | Да | Домашняя страница |
| Поиск пользователей | Да, страница | Да | Поиск; сам API требует авторизации |
| Мой профиль | Нет | Да | Редактирование личного профиля |
| Мои друзья | Нет | Да | Заявки и список друзей |
| Выйти из аккаунта | Нет | Да | POST logout |
| Войти | Да | Нет | Авторизация |
| Регистрация | Да | Нет | Создание аккаунта |

Входящие заявки отображаются числом рядом с пунктом «Мои друзья» и индикатором на кнопке меню. Число передаётся через incoming_friend_requests_count context processor.

### 4.2 Все маршруты

Корневой config/urls.py:
- /admin/ — стандартная Django admin.
- Остальные маршруты подключаются через include("main.urls").

| URL | name | View / класс | Доступ / назначение |
|---|---|---|---|
| / | HBase | home | Главная |
| /base/ | base | base | Отображение базового шаблона, служебный маршрут |
| /reg/ | Register | register_view | Регистрация |
| /login/ | log | login_view | Вход |
| /logout/ | logout | Django LogoutView | Выход, POST |
| /profile/ | profile | profile_view | Личный профиль, login_required |
| /search/ | search | search_page | Страница поиска |
| /search-users/ | search_users | search_users | GET API поиска, login_required |
| /userprofile/<username>/ | userprofile | anthrprofile_view | Публичный профиль |
| /friends/ | friends | friends_view | Списки друзей и заявок, login_required |
| /friends/send/ | send_friend_request | send_friend_request | POST: отправить заявку |
| /friends/cancel/ | cancel_friend_request | cancel_friend_request | POST: отменить исходящую заявку |
| /friends/accept/ | accept_friend_request | accept_friend_request | POST: принять входящую заявку |
| /friends/reject/ | reject_friend_request | reject_friend_request | POST: отклонить входящую заявку |
| /friends/remove/ | remove_friend | remove_friend | POST: удалить друга |
| /password-reset/ | password_reset | Django PasswordResetView | Запрос восстановления |
| /password-reset/done/ | password_reset_done | Django PasswordResetDoneView | Экран после запроса |
| /reset/<uidb64>/<token>/ | password_reset_confirm | Django PasswordResetConfirmView | Установка нового пароля |
| /reset/done/ | password_reset_complete | Django PasswordResetCompleteView | Завершение восстановления |

Имена URL важны: шаблоны используют {% url '...' %}; при переименовании маршрутов нужно обновлять ссылки или сохранять прежние name.

### 4.3 Карта пользовательских переходов

\`\`\`text
ГОСТЬ
 ├── Главная /
 ├── Поиск /search/
 │    └── API /search-users/ требует входа
 ├── Войти /login/
 │    └── Забыли пароль? /password-reset/
 │         └── Письмо со ссылкой /reset/<uid>/<token>/
 │              └── Успех /reset/done/
 └── Регистрация /reg/
      └── После успешной регистрации → /profile/

АВТОРИЗОВАННЫЙ УЧАСТНИК
 ├── Главная /
 ├── Мой профиль /profile/
 ├── Поиск /search/
 │    └── Результат → /userprofile/<username>/
 ├── Мои друзья /friends/
 │    ├── Входящие: принять / отклонить
 │    ├── Исходящие: отменить
 │    └── Друзья: открыть профиль / удалить
 ├── Публичный профиль /userprofile/<username>/
 │    ├── Добавить в друзья
 │    ├── Отменить заявку
 │    ├── Принять / отклонить входящую
 │    └── Если друзья: контакты / удалить из друзей
 └── Выход /logout/
\`\`\`

## 5. Подробно о страницах и блоках интерфейса

### 5.1 Главная — HBase.html

Наследует base.html. Содержит:
- Заголовок «Добро пожаловать в InterSphere».
- Слайдер с тремя элементами .slide.
- Изображения: Zombatar_1.jpg, Prewiu.jpg и 3.jpg.
- Кнопки .prev и .next для переключения.

Замечания по текущему шаблону:
- Сейчас написана некорректная вложенность h1 внутри h1.
- Третий файл изображения не найден среди файлов static/images в GitHub.
- Контент слайдера пока минимальный: нет отдельных текстовых блоков, объясняющих функции сайта.
- JS-функции showSlide/startSlider управляют слайдером; проверить автопрокрутку, остановку/перезапуск и адаптивность.
- В недавней задаче планировалось привести слайдер к трём тематическим изображениям, подходящим сайту.

### 5.2 Регистрация — Register.html

Наследует auth_base.html. Справа форма, слева визуальная часть auth-оболочки.

Блоки формы:
- Заголовок «Создание аккаунта», подзаголовок.
- Логин: обязателен, минимум 4 символа, максимум 150.
- Электронная почта: необязательна при регистрации.
- Пароль и повтор пароля.
- Подсказки и сообщения об ошибках каждого поля.
- Общие ошибки формы.
- Кнопка «Зарегистрироваться».
- Ссылка на вход.

При успешной регистрации register_view сохраняет пользователя, авторизует его и перенаправляет на /profile/.

### 5.3 Вход — log.html

Наследует auth_base.html.

Блоки:
- Заголовок «С возвращением».
- Поле логина или электронной почты.
- Поле пароля.
- Ссылка «Забыли пароль?» на password_reset.
- Кнопка «Войти».
- Ссылка на регистрацию.

LoginForm ищет пользователя по email (без учёта регистра), если введённая строка содержит @, и передаёт username в стандартную Django-аутентификацию. После успешного входа login_view перенаправляет на личный профиль.

### 5.4 Общая оболочка авторизации — auth_base.html

Наследует base.html. Раздел auth-page содержит две колонки:

1. auth-visual — левая визуальная область. По умолчанию три текстовых слайда:
   - InterSphere — «Находи людей с похожими интересами».
   - Общение — «Знакомься, общайся и находи новых друзей».
   - Твои интересы — «Открывай для себя новые увлечения вместе с другими».
   Есть кнопки auth-prev/auth-next. На отдельных страницах восстановления блок auth_visual переопределяется инструкциями.
2. auth-form-area — правая колонка с блоком auth_content дочернего шаблона.

JS-функции showAuthSlide/startAuthSlider отвечают за слайдер авторизации.

### 5.5 Личный профиль — profile.html

Доступен только авторизованному пользователю. Содержит форму редактирования профиля с загрузкой файлов.

Структура блоков:
1. Заголовок «Мой профиль», username и краткое описание.
2. Сообщения Django messages.
3. Основная информация:
   - текущий аватар или заглушка;
   - выбор нового файла и предпросмотр;
   - описание «Немного о себе».
4. «Мои контакты»:
   - список социальных сетей и ссылок;
   - возможность добавлять/удалять строки;
   - выбор сети;
   - поле URL;
   - подсказка о доступности контактов только друзьям.
5. «Мои интересы»:
   - Игры;
   - Книги;
   - Фильмы и сериалы;
   - Музыка;
   - Спорт;
   - Творчество.
6. «Другие интересы» — свободный текст.
7. «Кого я ищу» — цели общения.
8. «Что важно в общении» — критерии/предпочтения.

Форма отправляет POST на текущий URL. В backend сохраняются description, other_interests, interests, search_goals, important, social_links и, если передан файл, avatar. После успешного сохранения показывается сообщение и происходит redirect на /profile/.

Проверка социальных ссылок:
- разрешённые сети: telegram, instagram, vk, discord;
- проверяются HTTPS, hostname из allowlist, отсутствие нестандартного порта и корректный путь;
- для Discord ожидается путь /users/<id>;
- ссылки сохраняются как список объектов network/url.
Старые данные social_links в формате dict при чтении преобразуются в список для совместимости.

### 5.6 Публичный профиль — userprofile.html

URL /userprofile/<username>/. Основную информацию можно просматривать без авторизации.

Блоки:
1. Аватар и username.
2. Число друзей.
3. Описание или заглушка, если оно не заполнено.
4. Панель friend-actions для вошедшего посетителя, если это не его собственный профиль:
   - none — «Добавить в друзья»;
   - outgoing — «Отменить заявку»;
   - incoming — «Принять заявку» и «Отклонить»;
   - friends — «Вы друзья» и «Удалить из друзей».
5. Социальные контакты — отображаются только авторизованному пользователю со статусом friends.
6. «Интересы» — карточки игр, книг, фильмов/сериалов, музыки, спорта, творчества и других интересов.
7. «Кого ищет» — текстовые метки целей.
8. «Что важно в общении» — текстовые метки критериев.
9. Пустые состояния для незаполненного профиля и интересов.

Для самого владельца профиль показывает friend_status=self, панель действий не отображается.

### 5.7 Поиск — searching.html

Страница /search/. Макет .search-layout содержит две зоны.

Центральная зона .search-main:
- заголовок «Поиск пользователей»;
- пояснение «Найди людей по никнейму или общим интересам»;
- поле user-search-input;
- индикатор search-spinner;
- контейнер search-results;
- пустое состояние search-empty-hint.

Боковая панель .search-filters:
- заголовок «Интересы» и подсказка;
- кнопка clear-search-filters;
- раскрывающиеся группы с checkbox.

Список interest keys:
- Игры: game_shooter, game_strategy, game_rpg, game_survival, game_simulator, game_sandbox.
- Книги: book_fantasy, book_detective, book_classic, book_romance, book_history.
- Фильмы: film_action, film_comedy, film_drama, film_horror, film_scifi.
- Музыка: music_rock, music_pop, music_metal, music_classical, music_electronic.
- Спорт: sport_football, sport_basketball, sport_swimming, sport_running, sport_other.
- Творчество: creative_drawing, creative_animation, creative_music, creative_writing, creative_video.

Поиск отправляется в GET /search-users/ с параметрами q и повторяющимися interests. Сервер исключает текущего пользователя, фильтрует username через icontains, а при выбранных интересах ищет совпадение хотя бы по одному из них. Выдача сортируется по username и ограничена 10 участниками. JSON каждого результата включает username, common_interests_count и avatar_url.

Важно: search_page доступна гостю, но search_users защищён login_required. Гостевой UX следует проверить — возможно, нужно либо закрыть саму страницу, либо показать приглашение войти.

### 5.8 Друзья — friends.html

Страница /friends/, доступна после входа. Содержит три независимые секции:

1. Входящие заявки:
   - аватар или первая буква username;
   - username со ссылкой на публичный профиль;
   - «Принять» и «Отклонить».
2. Исходящие заявки:
   - аватар и username;
   - статус «Ожидает ответа»;
   - кнопка «Отменить».
3. Друзья:
   - аватар и username;
   - переход на публичный профиль;
   - кнопка «Удалить из друзей».

Для каждого списка есть собственное пустое состояние. На странице присутствует CSRF token; действия передаются через кнопки с data-action, data-request-id и/или data-user-id.

### 5.9 Восстановление пароля

Все четыре страницы наследуют auth_base.html. Левая область показывает пошаговую инструкцию, правая — форму или результат.

- password_reset.html: ввод email и отправка письма.
- password_reset_done.html: нейтральное сообщение, что если аккаунт существует, письмо отправлено; подсказка проверить Spam.
- password_reset_confirm.html: при validlink два поля нового пароля; при недействительной ссылке предложение запросить новую.
- password_reset_complete.html: сообщение об успешной смене пароля и ссылка на вход.
- password_reset_email.html: тело письма со ссылкой, сгенерированной Django.
- password_reset_subject.txt: тема письма.

Используются стандартные Django PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView и PasswordResetCompleteView с собственными шаблонами.

## 6. Backend: назначение файлов

### config/settings.py
Основные настройки проекта: INSTALLED_APPS, middleware, шаблоны, context processors, PostgreSQL, Supabase Storage, парольные validators, локализация, static files, email, ALLOWED_HOSTS, DEBUG.

### config/urls.py
Подключает Django admin на /admin/ и main.urls на корневом пути.

### main/urls.py
Единый список маршрутов приложения. При добавлении страниц и API endpoint регистрировать маршрут здесь; шаблоны должны использовать корректные URL names.

### main/views.py
Основные обработчики:
- base — рендер base.html.
- home — рендер HBase.html.
- register_view — регистрация, автоматический вход, redirect в профиль.
- login_view — вход, redirect в профиль.
- profile_view — чтение/сохранение профиля, контактов и аватара.
- search_page — страница поиска.
- search_users — GET API выдачи пользователей.
- anthrprofile_view — чужой профиль, статус дружбы, число друзей и разрешённые контакты.
- send_friend_request — отправка заявки.
- cancel_friend_request — отмена исходящей заявки.
- accept_friend_request — принятие входящей заявки.
- reject_friend_request — отклонение входящей заявки.
- remove_friend — удаление из друзей.
- friends_view — подготовка списков для friends.html.

Операции дружбы ограничены POST и авторизацией. В логике используются Django ORM, Q, Exists, OuterRef, transaction и timezone. Для проверки точного поведения каждого endpoint смотреть текущий код views.py — этот документ описывает общую роль, но не заменяет исходник.

### main/forms.py
RegisterForm наследуется от UserCreationForm:
- username: 4–150 символов;
- email: необязательный, проверяется EmailField;
- email должен быть уникален без учёта регистра;
- пароль и повтор пароля;
- пароль проходит Django validate_password.

LoginForm наследуется от AuthenticationForm:
- поле подписано «Логин или электронная почта»;
- если введён email, сначала ищется соответствующий User;
- если найден, в стандартную аутентификацию передаётся username.

### main/models.py

**Profile**
- user: OneToOneField на django.contrib.auth.models.User, related_name=profile.
- avatar: строковый путь к файлу в Supabase Storage.
- description: текст «о себе».
- other_interests: свободный текст дополнительных интересов.
- interests: JSONField, обычно объект с ключом selected, содержащим список ключей интересов.
- search_goals: JSONField со списком целей.
- important: JSONField со списком критериев общения.
- social_links: JSONField со списком социальных ссылок; код поддерживает чтение старого dict-формата.
- social_network и social_link: прежние/совместимые поля, оставшиеся после миграций.

**FriendRequest**
- sender и receiver: ForeignKey на User.
- status: pending, accepted или rejected.
- created_at: auto_now_add.
- CheckConstraint запрещает отправку заявки самому себе.
- Индексы по sender/status и receiver/status.

### main/signals.py и main/apps.py
MainConfig.ready импортирует main.signals. post_save сигнал на User автоматически создаёт Profile при создании пользователя.

### main/context_processors.py
- header_avatar — пытается получить Profile пользователя и signed URL аватара; возвращает header_avatar_url.
- incoming_friend_requests_count — считает pending заявки, где текущий пользователь receiver; возвращает incoming_friend_requests_count.

### main/storage.py
Работа с Supabase Storage через HTTP:
- формирует Storage API URL и apikey header;
- upload_avatar проверяет размер до 5 МБ, корректность изображения и разрешает JPEG/PNG/WEBP;
- создаёт уникальный путь с user id и UUID;
- отправляет объект в bucket avatars;
- get_avatar_url запрашивает signed URL со сроком действия 3600 секунд.

### main/validators.py
SpecialCharacterValidator проверяет наличие строчной буквы, заглавной буквы, цифры и специального символа. Подключён к AUTH_PASSWORD_VALIDATORS вместе со стандартными Django validators.

### main/migrations/
Содержит историю создания Profile, добавления other_interests, аватара, FriendRequest, старых полей соцсетей, JSON-поля social_links и миграции данных.

## 7. Схема данных

\`\`\`text
Django User
  │
  ├── 1:1 Profile
  │      ├── avatar: storage path
  │      ├── description: text
  │      ├── other_interests: text
  │      ├── interests: JSON { selected: [...] }
  │      ├── search_goals: JSON [...]
  │      ├── important: JSON [...]
  │      └── social_links: JSON [{ network, url }, ...]
  │
  ├── 1:N FriendRequest через sender
  └── 1:N FriendRequest через receiver

FriendRequest.status:
  pending  — заявка ожидает ответа
  accepted — дружба установлена
  rejected — отклонено / завершено
\`\`\`

Дружба представлена принятой записью FriendRequest между двумя участниками. В публичном профиле backend ищет последнюю запись для пары пользователей. Встречная заявка на существующую pending-заявку может переводить связь в accepted. Удаление друга переводит принятую запись в rejected, а не обязательно удаляет запись физически. При изменении этой логики важно учитывать повторные заявки и историю отношений.

## 8. Клиентский JavaScript

Файл main/static/CSS/javascript.js подключён глобально с defer. Выявленные функции:

- initializePage — запуск/инициализация поведения страницы.
- showSlide, startSlider — слайдер главной.
- showAuthSlide, startAuthSlider — слайдер авторизации.
- getSelectedInterests — получение выбранных фильтров.
- searchUsers, scheduleSearch — запросы поиска и планирование поиска.
- showUsers — отрисовка результатов.
- closeResults — закрытие/очистка области результатов.
- showMessage — сообщения в области поиска.
- showToast — временные уведомления.
- showConfirm, closeConfirm — модальное подтверждение удаления.
- executeFriendAction — AJAX/POST действие дружбы.
- updateSocialAddButton — состояние интерфейса добавления социальной ссылки.

Ключевые DOM hooks, обнаруженные в JS:
- #menu-toggle, #site-menu — меню.
- .slide, .prev, .next — главный слайдер.
- #user-search-input, #search-results, #search-spinner, #search-empty-hint — поиск.
- #clear-search-filters — очистка фильтров.
- #confirm-overlay, #confirm-cancel, #confirm-accept — подтверждение.
- .auth-slide, .auth-prev, .auth-next — auth-слайдер.
- #social-links-list, #social-add-button, #social-network-selector, #social-network-select — контакты.

Для новых интерактивных элементов нужно согласовывать HTML hooks в шаблонах и селекторы/обработчики в javascript.js. JS общий для всех страниц, поэтому код должен безопасно работать, когда нужного элемента на конкретной странице нет.

## 9. Визуальная система CSS

Основной файл: main/static/CSS/style.css. В начале файла определены CSS variables:

| Переменная | Значение |
|---|---|
| --background | #101212 |
| --surface | #171A1A |
| --card | #1C2020 |
| --border | #303636 |
| --text | #E6E9E8 |
| --text-muted | #929B98 |
| --accent | #E872E2 |
| --accent-hover | #B528AE |
| --danger | #DF6666 |
| --header-height | 72px |

Общий стиль: тёмная нейтральная база, светлый текст, розово-фиолетовый акцент, карточки и тонкие границы. CSS содержит блоки для:
- шапки, логотипа, меню, аватара и счётчика заявок;
- общих кнопок, контейнеров, footer;
- главного слайдера;
- страницы поиска и боковых фильтров;
- личного/публичного профиля;
- интересов и тегов;
- социальных ссылок;
- карточек друзей и действий;
- auth-страниц и слайдера;
- модального подтверждения и toast;
- адаптивных состояний.

В файле есть media queries для ширин 800px, 650px и 600px, а также hover:none. При доработке не вводить параллельную палитру: использовать текущие CSS variables и проверять desktop/mobile.

## 10. Основные правила доступа и приватности

- Редактирование профиля требует авторизации.
- Поиск через search_users требует авторизации.
- Страница друзей требует авторизации.
- Операции с заявками и удалением дружбы выполняются POST-запросами и требуют авторизации.
- Публичный профиль доступен для просмотра без входа.
- Социальные контакты публичного профиля выдаются только авторизованному посетителю, если между ним и владельцем профиля установлен статус friends.
- Аватары хранятся в Supabase Storage; для отображения backend запрашивает подписанные URL.
- Изменяющие POST-формы используют CSRF token.

Не ослаблять эти правила при изменении шаблонов или views. Особенно важно не отдавать социальные контакты гостям и пользователям без принятой дружбы.

## 11. Известные замечания и точки проверки

Это наблюдения по репозиторию, а не утверждение, что сайт обязательно сломан в production:

1. **Главная:** HBase.html содержит вложенный h1 внутри h1.
2. **Изображение слайдера:** шаблон ссылается на CSS/images/3.jpg, но файл не найден в просмотренном static/images tree.
3. **DEBUG:** settings.py содержит DEBUG=True. Для production необходимо безопасное значение False и корректная конфигурация окружения.
4. **SQLite в Git:** db.sqlite3 присутствует в репозитории, хотя settings.py использует PostgreSQL. Нужно решить, нужен ли этот файл в Git; не коммитить пользовательские данные/локальную базу без необходимости.
5. **Гостевой поиск:** сама страница /search/ открыта, API /search-users/ защищён. Нужен понятный UX для гостя.
6. **Тесты:** main/tests.py не выглядит полноценным набором тестов. Основные сценарии дружбы, регистрации, профиля, приватности контактов и восстановления пароля желательно покрыть тестами.
7. **Количество друзей:** текущий счётчик считается по количеству accepted FriendRequest, где пользователь sender или receiver. Если в будущем появятся дублирующиеся записи на одну пару, число может быть завышено — учитывать при изменении модели.
8. **Старые поля соцсетей:** social_network/social_link остаются в модели наряду с social_links. Перед удалением проверить миграции и совместимость данных.
9. **Статус дружбы:** публичный профиль ориентируется на последнюю запись отношений для пары. При изменении повторных заявок сохранять однозначное состояние.
10. **Почта регистрации:** email необязателен, но восстановление пароля требует доступного адреса. Пользователь без email не сможет пройти стандартный сценарий восстановления.
11. **Время:** TIME_ZONE=UTC. Проверить, соответствует ли это желаемому отображению дат для пользователей Казахстана.
12. **Безопасность:** не выводить секреты в логи, шаблоны, ответы API и документацию.

## 12. Как ориентироваться в коде при изменениях

- Изменение маршрута/URL name: main/urls.py, затем проверить {% url %} во всех шаблонах.
- Изменение навигации: main/templates/base.html + CSS/JS для меню.
- Изменение главной страницы: HBase.html + style.css + javascript.js.
- Изменение входа/регистрации: forms.py, views.py, Register.html/log.html, auth_base.html, validators.py и settings.py.
- Изменение полей профиля: models.py, profile.html, userprofile.html, profile_view в views.py, миграция БД.
- Изменение поиска: searching.html, search_users в views.py, javascript.js, allowlist interest keys.
- Изменение дружбы: FriendRequest в models.py, соответствующие views, friends.html, userprofile.html, javascript.js.
- Изменение аватаров: profile_view, storage.py, context_processors.py, шаблоны с аватарами.
- Изменение восстановления пароля: main/urls.py, четыре password_reset шаблона, email template, settings.py.
- Изменение дизайна: style.css; сохранять единую палитру и проверять адаптивность.

После изменений проверять не только отдельную страницу, но и полный пользовательский путь: регистрация → профиль → поиск → заявка → принятие → отображение контактов → удаление друга; отдельно проверить гостевой режим и восстановление пароля.

## 13. Инструкция для ИИ, который будет помогать с проектом

Считай этот документ картой проекта, но перед написанием кода сверяйся с актуальными файлами репозитория: код может измениться после даты создания документа. Не выдумывай файлы, поля, URL или функции. Если информации недостаточно — открой соответствующий исходник.

Правила работы:
- Сначала определи, какие файлы и компоненты затронет изменение.
- Не переписывай целые файлы без необходимости.
- Сохраняй существующий стиль именования, архитектуру Django и текущие CSS variables.
- Для новых полей моделей создавай миграции.
- Для POST действий сохраняй CSRF и проверку прав пользователя на сервере.
- Не доверяй только frontend-проверкам; валидируй данные в backend.
- Не раскрывай контакты, аватары и персональные данные сверх предусмотренных правил доступа.
- Учитывай, что email при регистрации необязателен.
- После изменения перечисляй изменённые файлы и объясняй, как проверить результат.
- Не включай в документацию секреты и содержимое .env.

**Главная цель InterSphere:** сделать понятную, надёжную и удобную платформу, в которой пользователь может находить людей по интересам и безопасно формировать дружеские связи.
