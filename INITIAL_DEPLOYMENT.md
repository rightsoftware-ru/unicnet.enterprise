# Первоначальное развёртывание UnicNet

Инструкция для развёртывания на одном Linux-хосте с Docker Engine 24+ и Compose v2. Рабочий каталог — корень репозитория (на стенде обычно `/opt/unicnet.enterprise`).

## Оглавление

- [Требования](#требования)
- [Состав поставки](#состав-поставки)
- [Архитектура](#архитектура)
- [Подготовка окружения](#подготовка-окружения)
- [Автоматическая установка](#автоматическая-установка)
- [Ручная установка](#ручная-установка)
- [Проверка после установки](#проверка-после-установки)
- [Лицензия](#лицензия)
- [Обновление образов](#обновление-образов)

## Требования

| Компонент | Версия / условие |
|---|---|
| ОС | Linux x86-64, Ubuntu 22.04 / 24.04 LTS |
| Docker Engine | 24+ |
| Docker Compose | v2 (`docker compose`) |
| Утилиты | `tar` для распаковки архива и просмотра реквизитов первого входа, `git` для установки из репозитория |
| Права | пользователь в группе `docker` |
| Сеть | доступ к `cr.yandex` для загрузки образов, [свободные порты служб](docs/OPERATIONS.md#network) |
| Лицензия | файл `license.txt` от поставщика |

Образы по умолчанию — PostgreSQL `18`, Keycloak `26.7.0`, Frontend, Backend, Router, Logger и SysLog `prod-20261222`, Vault и инициализатор `rc-init-test-20261026`. Для первого запуска используйте фиксированные теги из поставки.

## Состав поставки

| Файл / каталог | Назначение |
|---|---|
| `compose.yml` | описание стека Docker Compose |
| `.env.example` | шаблон переменных окружения |
| `compose.pg.yml`, `compose.keycloak.yml` | встроенные PostgreSQL и Keycloak |
| `infrastructure.example.json` | шаблон настроек PostgreSQL и Keycloak |
| `frontend-settings.example.json` | шаблон настроек Frontend |
| `examples/` | примеры подключения внешних PostgreSQL и Keycloak |
| `entrypoints/` | инициализатор и файлы запуска внутри контейнеров |
| `registry-token.txt` | токен для скачивания образов |

[Схемы архитектуры и процесса установки](docs/ARCHITECTURE.md) · [Состав поставки](docs/DEPLOYMENT-DETAILS.md).

## Архитектура

Схема для установки со встроенными PostgreSQL и Keycloak.

```mermaid
flowchart TB
  browser[Browser]
  subgraph host["Host"]
    front["Frontend :8080"]
    back["Backend :30111"]
    router["Router :30115"]
    syslog["SysLog :8001 / 514 UDP"]
    logger["Logger :8082"]
    vault["Vault 127.0.0.1:8200"]
    kc["Keycloak :8095"]
    pg[("PostgreSQL 18")]
  end
  devices[Network devices]
  browser --> front
  browser --> kc
  front --> back
  front --> vault
  front --> syslog
  front --> router
  back --> vault
  back --> logger
  router --> back
  router --> vault
  logger --> vault
  syslog --> vault
  back --> kc
  back --> pg
  vault --> pg
  kc --> pg
  logger --> pg
  syslog --> pg
  router --> devices
  devices --> syslog
```

- **PostgreSQL 18** — единое хранилище данных.
- **Unic.Vault** — секреты и конфигурация приложений.
- **Keycloak** — аутентификация; realm `unicnet` импортируется при старте.
- **Frontend, Backend, Router, Logger, SysLog** — сервисы UnicNet.

Клиентам Vault передаются `Vault__Url` и параметры подписи JWT. Задание `prepare` генерирует пароли, ключи и файлы конфигурации в томах Docker. Задание `init` записывает настройки в Vault и настраивает Keycloak. Для встроенного Keycloak создаются realm `unicnet`, клиент `FrontUiV2` и пользователь `admin`.

## Подготовка окружения

Для установки из архива выполните:

```bash
mkdir unicnet.enterprise
tar -xzf unicnet-20261222.tar.gz -C unicnet.enterprise
cd unicnet.enterprise
```

Для установки из Git вместо распаковки архива выполните:

```bash
git clone --branch feat/unicnet-compose-rc-init-test --single-branch https://github.com/rightsoftware-ru/unicnet.enterprise.git
cd unicnet.enterprise
```

<a id="variants"></a>
### 1. Создать `.env`

Для новой установки со встроенными PostgreSQL и Keycloak (вариант 1):

```bash
cp .env.example .env
cp infrastructure.example.json infrastructure.json
```

Если используются внешние службы, вместо этих двух команд скопируйте соответствующую пару файлов и заполните `infrastructure.json` по [инструкции подключения](docs/EXTERNAL-SERVICES.md).

| Вариант | Скопировать в `.env` | Скопировать в `infrastructure.json` |
|---|---|---|
| 2. Внешний PostgreSQL | `examples/external-postgres.env` | `examples/external-postgres.json` |
| 3. Внешний Keycloak | `examples/external-keycloak.env` | `examples/external-keycloak.json` |
| 4. Обе службы внешние | `examples/external-both.env` | `examples/external-both.json` |

### 2. Заполнить `.env`

Отредактируйте `.env`. Замените `localhost` и пример сети на свои значения.

| Переменная | Назначение |
|---|---|
| `UNICNET_HOST` | IP-адрес или DNS-имя хоста без протокола и порта, доступное пользователям |
| `UNICNET_CIDR` | сеть устройств, с которыми работает Router, например `10.0.26.0/24` |
| `COMPOSE_FILE`, `COMPOSE_PATH_SEPARATOR` | состав стека и разделитель путей из выбранного шаблона |
| `UNICNET_*_TAG`, `PG_IMAGE_TAG`, `KEYCLOAK_IMAGE_TAG` | [теги образов по сервисам](docs/OPERATIONS.md#release) |

Создайте файл настроек Frontend и ограничьте доступ к рабочим файлам:

```bash
test -e frontend-settings.json || cp frontend-settings.example.json frontend-settings.json
chmod 600 .env infrastructure.json
```

Для изменения сети после установки см. [смену CIDR через Vault](docs/OPERATIONS.md#router-cidr).

<a id="start"></a>
### 3. Войти в Yandex Container Registry

От того же пользователя, который будет запускать `docker compose`:

```bash
chmod 600 registry-token.txt
docker login --username oauth --password-stdin cr.yandex < registry-token.txt
```

Ожидается `Login Succeeded`. При HTTP 401 [проверьте токен](docs/OPERATIONS.md#registry-token).

До запуска положите `license.txt` рядом с `compose.yml` и выполните `chmod 600 license.txt`. Выберите один способ установки ниже. Для скачивания образов лицензия не требуется.

## Автоматическая установка

После подготовки окружения выполните команды по очереди. При ошибке устраните её перед следующим шагом.

```bash
docker compose config --quiet
docker compose pull
docker compose up -d
```

```mermaid
sequenceDiagram
  actor Op as Operator
  participant C as Compose
  participant I as unicnetinit
  participant V as Vault
  participant KC as Keycloak
  Op->>Op: .env, infrastructure.json, license.txt, docker login
  Op->>C: docker compose pull
  Op->>C: docker compose up -d
  C->>I: prepare
  C->>C: запуск PostgreSQL
  C->>I: database
  C->>C: запуск Vault и Keycloak
  C->>I: init
  I->>KC: настройка realm и пользователей
  I->>V: загрузка настроек
  C->>C: запуск приложений
  C->>I: verify
```

### Что делает Docker Compose

1. `prepare` проверяет параметры и лицензию, создаёт секреты и конфигурацию.
2. Запускается встроенный PostgreSQL. `database` проверяет принадлежность базы.
3. Запускаются Vault и встроенный Keycloak.
4. `init` настраивает Keycloak и загружает секреты в Vault.
5. Запускаются Logger, Router, SysLog, Backend и Frontend.
6. `verify` проверяет готовность служб и закрытие bootstrap API Vault. При первом запуске дополнительно проверяет вход администратора и доступ к настройке прав.

Перейдите к [проверке после установки](#проверка-после-установки).

## Ручная установка

Для поэтапного запуска выполните [подготовку окружения](#подготовка-окружения). Пароли Keycloak и секреты Vault создаются автоматически и при этом способе установки.

### 1. Загрузить образы

```bash
docker compose config --quiet
docker compose pull
```

### 2. Поднять базовые сервисы и загрузить секреты в Vault

```bash
docker compose up -d init
docker compose ps -a
docker compose logs --tail 20 init
```

Compose запускает зависимости `init` в нужном порядке. Дождитесь `Exited (0)` у заданий `prepare`, `database` и `init`. При ошибке проверьте журнал соответствующего задания.

### 3. Запустить полный стек

```bash
docker compose up -d
```

<a id="login"></a>

## Проверка после установки

```bash
docker compose ps -a
docker compose logs --tail 20 verify
```

Задания `prepare`, `database`, `init`, `verify` должны завершиться с кодом 0. Остальные службы должны иметь статус `healthy`. При `Created` или `health: starting` подождите и повторите проверку.

Для просмотра реквизитов первого входа выполните в приватном терминале сервера:

```bash
docker compose cp prepare:/state/initial-admin.json - | tar -xO
```

- UI — `http://<host>:8080/`. Логин `admin`, пароль в поле `password`.
- Админка встроенного Keycloak — `http://<host>:8095/admin/`. Начальные реквизиты те же. После смены пароля записи в двух realms обновляются отдельно.
- Для готового внешнего realm используйте учётную запись приложения, указанную в `login_username` и `login_password` в `infrastructure.json`.

Не передавайте вывод команды в поддержку. [Первый вход и права пользователей](docs/README-FIRST-RUN.md).

| Сервис | URL / проверка |
|---|---|
| Frontend | `http://<host>:8080/` |
| Backend | `http://127.0.0.1:30111/health/ready` |
| SysLog | `http://127.0.0.1:8001/health/live` |
| Встроенный Keycloak | `http://127.0.0.1:8095/realms/unicnet/.well-known/openid-configuration` |
| Router | `docker compose ps router` — `healthy` |

Дополнительно проверьте счётчик **Логи устройств** на главной странице. На пустой базе ожидается `0`. Если слева остаётся `Loading...`, см. [диагностику SysLog](docs/OPERATIONS.md#syslog-auth).

## Лицензия

Лицензия — JWT в файле `license.txt`, одна строка без кавычек. Инициализатор передаёт её в Frontend, Backend и Router как `UniCommLicenseData`. Токен `registry-token.txt` служит только для скачивания образов.

### Обновление лицензии

После первоначальной установки инициализатор проверяет контрольную сумму лицензии. Для её замены согласуйте порядок обновления с поставщиком. Простая подмена файла приведёт к ошибке `prepare`.

## Обновление образов

Перед обновлением сделайте `pg_dump` и сохраните [настройки и данные](docs/OPERATIONS.md#data). Сверьте [совместимые версии](docs/OPERATIONS.md#release) с поставщиком.

1. Измените в рабочем `.env` только теги согласованных сервисов. Не копируйте шаблон поверх действующего `.env`.
2. Проверьте состав образов и загрузите их:

```bash
docker compose config --images | sort -u
docker compose pull
```

3. Если для выбранных версий не требуется отдельная миграция, выполните `docker compose up -d` и повторите [проверку после установки](#проверка-после-установки).

Данные PostgreSQL хранятся в томе `postgres-data` проекта Compose. Не выполняйте `docker compose down -v`. После миграции базы откат образов может потребовать восстановления данных из резервной копии.
