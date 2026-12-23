# Первоначальное развёртывание UnicNet

Прочитайте разделы 1 и 2. Затем выберите **один** вариант установки в разделах 3–6 и перейдите к проверке в разделе 7. Все команды выполняются на Linux-сервере, кроме явно указанных действий администратора внешних служб.

## Оглавление

- [1. Общие сведения](#s1)
  - [1.1. Требования к серверу](#s1-1)
  - [1.2. Требования к программному обеспечению](#s1-2)
  - [1.3. Сетевые требования и порты](#s1-3)
  - [1.4. Состав поставки](#s1-4)
  - [1.5. Архитектура решения](#s1-5)
  - [1.6. Выбор варианта установки](#s1-6)
- [2. Подготовка окружения](#s2)
  - [2.1. Получение поставки из GitHub или архива](#s2-1)
  - [2.2. Проверка Docker и Docker Compose](#s2-2)
  - [2.3. Получение и размещение лицензии](#s2-3)
  - [2.4. Авторизация в Yandex Container Registry](#s2-4)
  - [2.5. Общие параметры .env](#s2-5)
  - [2.6. Версии Docker-образов](#s2-6)
  - [2.7. Подготовка frontend-settings.json](#s2-7)
- [3. Вариант 1. Полная установка](#s3)
  - [3.1. Схема развёртывания](#s3-1)
  - [3.2. Создание файлов конфигурации](#s3-2)
  - [3.3. Настройка .env](#s3-3)
  - [3.4. Настройка infrastructure.json](#s3-4)
  - [3.5. Загрузка образов](#s3-5)
  - [3.6. Запуск сервисов](#s3-6)
  - [3.7. Проверка установки](#s3-7)
  - [3.8. Получение реквизитов первого входа](#s3-8)
- [4. Вариант 2. Внешний PostgreSQL и встроенный Keycloak](#s4)
  - [4.1. Схема развёртывания](#s4-1)
  - [4.2. Требования к внешнему PostgreSQL](#s4-2)
  - [4.3. Подготовка базы данных и пользователя](#s4-3)
  - [4.4. Проверка подключения к PostgreSQL](#s4-4)
  - [4.5. Создание файлов конфигурации](#s4-5)
  - [4.6. Настройка .env](#s4-6)
  - [4.7. Настройка infrastructure.json](#s4-7)
  - [4.8. Загрузка образов и запуск](#s4-8)
  - [4.9. Проверка установки](#s4-9)
  - [4.10. Получение реквизитов первого входа](#s4-10)
- [5. Вариант 3. Встроенный PostgreSQL и внешний Keycloak](#s5)
  - [5.1. Схема развёртывания](#s5-1)
  - [5.2. Требования к внешнему Keycloak](#s5-2)
  - [5.3. Создание нового realm](#s5-3)
  - [5.4. Использование существующего realm](#s5-4)
  - [5.5. Настройка прав служебной записи и проверка Keycloak](#s5-5)
  - [5.6. Создание файлов конфигурации](#s5-6)
  - [5.7. Настройка .env](#s5-7)
  - [5.8. Настройка infrastructure.json](#s5-8)
  - [5.9. Загрузка образов и запуск](#s5-9)
  - [5.10. Проверка установки и авторизации](#s5-10)
- [6. Вариант 4. Внешние PostgreSQL и Keycloak](#s6)
  - [6.1. Схема развёртывания](#s6-1)
  - [6.2. Подготовка внешнего PostgreSQL](#s6-2)
  - [6.3. Подготовка внешнего Keycloak](#s6-3)
  - [6.4. Проверка доступности внешних служб](#s6-4)
  - [6.5. Создание файлов конфигурации](#s6-5)
  - [6.6. Настройка .env](#s6-6)
  - [6.7. Настройка infrastructure.json](#s6-7)
  - [6.8. Загрузка образов и запуск](#s6-8)
  - [6.9. Проверка установки и авторизации](#s6-9)
- [7. Проверка работоспособности](#s7)
  - [7.1. Проверка состояния контейнеров](#s7-1)
  - [7.2. Проверка инициализации Vault](#s7-2)
  - [7.3. Проверка лицензии](#s7-3)
  - [7.4. Проверка веб-интерфейса](#s7-4)
  - [7.5. Проверка доступности сервисов](#s7-5)
  - [7.6. Проверка SysLog](#s7-6)
- [8. Эксплуатация](#s8)
  - [8.1. Остановка и запуск](#s8-1)
  - [8.2. Изменение CIDR через Vault](#s8-2)
  - [8.3. Изменение паролей](#s8-3)
  - [8.4. Обновление лицензии](#s8-4)
  - [8.5. Обновление токена реестра](#s8-5)
  - [8.6. Обновление Docker-образов](#s8-6)
  - [8.7. Резервное копирование и восстановление](#s8-7)
- [9. Диагностика и устранение неисправностей](#s9)
  - [9.1. Ошибки загрузки образов](#s9-1)
  - [9.2. Ошибки подключения к PostgreSQL](#s9-2)
  - [9.3. Ошибки авторизации Keycloak](#s9-3)
  - [9.4. Ошибки инициализации Vault](#s9-4)
  - [9.5. Ошибки лицензирования](#s9-5)
  - [9.6. Просмотр журналов контейнеров](#s9-6)

<a id="s1"></a>
## 1. Общие сведения

<a id="s1-1"></a>
### 1.1. Требования к серверу

Инструкция предназначена для новой установки на одном сервере Linux x86-64. Проверенный вариант со встроенными службами работал на Ubuntu 24.04.2 LTS, 4 vCPU, 5,8 ГиБ RAM, 4 ГиБ swap и корневом разделе 24 ГиБ. Это параметры тестового стенда. Для расчёта ресурсов согласуйте с поставщиком число устройств, частоту опроса, объём и срок хранения событий и число пользователей.

Для действующей установки используйте [раздел 8](#s8). Повторное копирование шаблонов поверх рабочих файлов может нарушить запуск.

<a id="s1-2"></a>
### 1.2. Требования к программному обеспечению

| Компонент | Требование |
|---|---|
| Docker Engine | 24 или новее |
| Docker Compose | Плагин v2 или новее, команда `docker compose` |
| Права | Доступ к Docker и запись в каталог установки |
| Утилиты | `tar` для архива и просмотра начальных реквизитов, `curl` для HTTP-проверок, `git` при получении из GitHub |
| Внешняя БД | Клиент `psql` для предварительной проверки подключения в вариантах 2 и 4 |

На сервере не требуется устанавливать Python или .NET. Инициализатор и приложения поставляются в готовых образах.

<a id="s1-3"></a>
### 1.3. Сетевые требования и порты

| Назначение | Порт на сервере |
|---|---|
| Frontend | TCP 8080 |
| Встроенный Keycloak, варианты 1 и 2 | TCP 8095 |
| Backend, Router, Logger | TCP 30111, 30115, 8082 соответственно |
| SysLog | TCP 8001 для API, UDP 514, TCP и UDP 601, TCP 6514 для событий |
| Vault | TCP 8200 только на `127.0.0.1` |
| Встроенный PostgreSQL | Слушает 5432 внутри сети Compose, порт хоста не занимает |

Проверьте, что порты свободны. Ограничьте доступ к API и административным портам доверенными сетями. Публикация порта 6514 сама по себе не настраивает TLS. В поставке интерфейс работает по HTTP. Для HTTPS заранее согласуйте адреса и прокси.

Серверу нужен доступ к `cr.yandex` и адресам загрузки образов. Контейнеры должны разрешать имена внешних служб и иметь доступ к их портам. Для корпоративного центра сертификации до запуска согласуйте установку цепочки доверия внутри образов. Установка сертификата только на хосте недостаточна.

<a id="s1-4"></a>
### 1.4. Состав поставки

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
| `docs/` | Дополнительные инструкции по эксплуатации и правам |
| `User.Guide.UnicNet.v1.9.pdf`, `User.Guide.UnicNet.v1.9.docx` | Руководство пользователя |

Файл лицензии поставщик передаёт отдельно. Файлы `.env`, `infrastructure.json` и `frontend-settings.json` создаются на сервере.

<a id="s1-5"></a>
### 1.5. Архитектура решения

Пользователь открывает Frontend. Backend обрабатывает запросы и проверяет права через Keycloak. Router работает с оборудованием, Logger хранит журналы приложения, SysLog принимает события устройств. Vault выдаёт настройки сервисам. PostgreSQL хранит данные UnicNet и встроенного Keycloak.

Порядок первого запуска:

```mermaid
flowchart TD
  A[prepare] --> P[PostgreSQL]
  P --> D[database]
  D --> V[Vault]
  D --> K[Keycloak]
  V --> I[init]
  K --> I
  I --> L[Logger]
  L --> R[Router и SysLog]
  R --> B[Backend]
  B --> F[Frontend]
  F --> T[verify]
```

При внешних PostgreSQL или Keycloak соответствующие службы должны работать до установки. Compose их не запускает. Задания `prepare`, `database`, `init` и `verify` выполняются внутри контейнеров. Вручную заполнять Vault или запускать установочные скрипты на хосте не нужно.

<a id="variants"></a>
<a id="s1-6"></a>
### 1.6. Выбор варианта установки

| Вариант | PostgreSQL | Keycloak | Постоянные службы |
|---|---|---|---|
| [1. Полная установка](#s3) | Встроенный | Встроенный | 8 |
| [2. Внешний PostgreSQL](#s4) | Внешний | Встроенный | 7 |
| [3. Внешний Keycloak](#s5) | Встроенный | Внешний | 7 |
| [4. Обе службы внешние](#s6) | Внешний | Внешний | 6 |

Если внешних служб нет, выберите вариант 1. Для поставки от 22 декабря 2026 года полностью проверен вариант 1. Для вариантов 2–4 проверена конфигурация Compose. Подключение, TLS и права нужно проверить в вашей инфраструктуре.

Выполните [общую подготовку](#s2), затем **только один** выбранный вариант. Не переключайте вариант на уже настроенной системе.

<a id="s2"></a>
## 2. Подготовка окружения

<a id="s2-1"></a>
### 2.1. Получение поставки из GitHub или архива

Выполните один из двух блоков команд в каталоге, где будет размещена установка. Каталог `unicnet.enterprise` должен быть новым.

**Из архива поставщика** (по возможности сначала сверьте контрольную сумму по полученному файлу `.sha256`):

```bash
mkdir unicnet.enterprise
tar -xzf unicnet-20261222.tar.gz -C unicnet.enterprise
cd unicnet.enterprise
```

**Из GitHub**:

```bash
git clone --branch feat/unicnet-compose-rc-init-test --single-branch https://github.com/rightsoftware-ru/unicnet.enterprise.git
cd unicnet.enterprise
```

Все дальнейшие команды выполняйте в каталоге с `compose.yml` под одной учётной записью. Проверьте наличие скрытого файла `.env.example` командой `ls -a`. Не копируйте рабочую конфигурацию с другого стенда.

<a id="s2-2"></a>
### 2.2. Проверка Docker и Docker Compose

```bash
docker version
docker compose version
```

В выводе первой команды должны присутствовать Client и Server. Если нет доступа к серверу Docker, обратитесь к администратору.

<a id="s2-3"></a>
### 2.3. Получение и размещение лицензии

Поместите выданный поставщиком `license.txt` рядом с `compose.yml`. В файле должна быть одна строка с лицензией без кавычек. Проверьте наличие непустого файла:

```bash
test -s license.txt && chmod 600 license.txt && echo "Файл лицензии найден"
```

Если сообщения нет, проверьте путь и права. Образы можно скачать заранее. Для запуска `prepare` лицензия обязательна.

<a id="start"></a>
<a id="s2-4"></a>
### 2.4. Авторизация в Yandex Container Registry

В файле `registry-token.txt` находится токен скачивания образов. Выполните:

```bash
chmod 600 registry-token.txt
docker login --username oauth --password-stdin cr.yandex < registry-token.txt
```

Ожидается `Login Succeeded`. При ошибке перейдите к [диагностике реестра](#s9-1).

<a id="s2-5"></a>
### 2.5. Общие параметры .env

На этом шаге определите значения для своего сервера. Сам файл `.env` создайте в выбранном варианте установки.

| Параметр | Как заполнить |
|---|---|
| `UNICNET_HOST` | DNS-имя или IP сервера, доступное пользователям, без протокола и порта |
| `UNICNET_CIDR` | Сеть устройств для Router. Может отличаться от сети самого сервера |
| `COMPOSE_FILE` | Список файлов Compose из шаблона выбранного варианта |
| `COMPOSE_PATH_SEPARATOR` | Оставьте символ вертикальной черты из шаблона |

Адреса `un.example.org` и `192.0.2.0/24` в примерах замените своими. Строки `.env` вводятся в файл. Не выполняйте их как команды оболочки. Compose автоматически читает этот файл.

<a id="s2-6"></a>
### 2.6. Версии Docker-образов

Версии для новой установки приведены ниже. При внешних PostgreSQL или Keycloak соответствующие контейнеры не запускаются.

| Служба | Переменная в `.env` | Тег |
|---|---|---|
| Vault | `UNICNET_VAULT_TAG` | `rc-init-test-20261026` |
| Logger | `UNICNET_LOGGER_TAG` | `prod-20261222` |
| Router | `UNICNET_ROUTER_TAG` | `prod-20261222` |
| SysLog | `UNICNET_SYSLOG_TAG` | `prod-20261222` |
| Backend | `UNICNET_BACKEND_TAG` | `prod-20261222` |
| Frontend | `UNICNET_FRONTEND_TAG` | `prod-20261222` |
| Инициализатор | `UNICNET_INIT_TAG` | `rc-init-test-20261026` |
| PostgreSQL | `PG_IMAGE_TAG` | `18` |
| Keycloak | `KEYCLOAK_IMAGE_TAG` | `26.7.0` |

Для первого запуска сохраните теги из шаблона. Изменение одного тега не меняет теги других сервисов.

<a id="s2-7"></a>
### 2.7. Подготовка frontend-settings.json

Создайте файл, если он ещё отсутствует. При первом запуске приложение заполнит его автоматически.

```bash
test -e frontend-settings.json || cp frontend-settings.example.json frontend-settings.json
```

Перейдите к своему варианту: [полная установка](#s3), [внешний PostgreSQL](#s4), [внешний Keycloak](#s5) или [обе службы внешние](#s6).

<a id="s3"></a>
## 3. Вариант 1. Полная установка

<a id="s3-1"></a>
### 3.1. Схема развёртывания

Сначала выполните [общую подготовку](#s2). PostgreSQL запускает Compose. Встроенный Keycloak хранит свои таблицы в базе UnicNet.

```mermaid
flowchart LR
  U[Браузер] --> F
  subgraph H["Сервер UnicNet"]
    F[Frontend] --> A[Backend]
    A --> V[Vault]
    F --> R[Router]
    F --> L[Logger]
    F --> S[SysLog]
    P[("PostgreSQL")]
    K["Keycloak"]
  end
  R --> A
  S --> P
  L --> P
  V --> P
  A --> P
  A --> K
  K --> P
```

<a id="s3-2"></a>
### 3.2. Создание файлов конфигурации

```bash
cp .env.example .env
cp infrastructure.example.json infrastructure.json
chmod 600 .env infrastructure.json
```

<a id="s3-3"></a>
### 3.3. Настройка .env

Откройте `.env` в редакторе. Замените `UNICNET_HOST` и `UNICNET_CIDR` на свои значения. Остальные строки сохраните как в шаблоне.

```dotenv
COMPOSE_PATH_SEPARATOR=|
COMPOSE_FILE=compose.yml|compose.pg.yml|compose.keycloak.yml
UNICNET_VAULT_TAG=rc-init-test-20261026
UNICNET_LOGGER_TAG=prod-20261222
UNICNET_ROUTER_TAG=prod-20261222
UNICNET_SYSLOG_TAG=prod-20261222
UNICNET_BACKEND_TAG=prod-20261222
UNICNET_FRONTEND_TAG=prod-20261222
UNICNET_INIT_TAG=rc-init-test-20261026
UNICNET_HOST=un.example.org
UNICNET_CIDR=192.0.2.0/24
PG_IMAGE_TAG=18
KEYCLOAK_IMAGE_TAG=26.7.0
```

<a id="s3-4"></a>
### 3.4. Настройка infrastructure.json

Проверьте содержимое `infrastructure.json`. Изменения не нужны.

```json
{
  "postgres": {"mode": "managed"},
  "keycloak": {"mode": "managed"}
}
```

<a id="s3-5"></a>
### 3.5. Загрузка образов

```bash
docker compose config --quiet
docker compose config --images | sort -u
```

Успешная проверка `config --quiet` ничего не выводит. Ожидается 9 разных образов. При ошибке не переходите к запуску. Скачайте образы после проверки:

```bash
docker compose pull
```

<a id="s3-6"></a>
### 3.6. Запуск сервисов

```bash
docker compose up -d
```

<a id="s3-7"></a>
### 3.7. Проверка установки

```bash
docker compose ps -a
docker compose logs --tail 20 verify
```

Дождитесь статуса `healthy` у 8 служб и `Exited (0)` у `prepare`, `database`, `init` и `verify`. В списке есть `pg` и `keycloak`.

<a id="s3-8"></a>
### 3.8. Получение реквизитов первого входа

Откройте `http://un.example.org:8080/`, заменив имя хоста на `UNICNET_HOST`. Логин `admin`. Пароль из поля `password` посмотрите в приватном терминале:

```bash
docker compose cp prepare:/state/initial-admin.json - | tar -xO
```

Для консоли `http://un.example.org:8095/admin/` действуют те же начальные реквизиты. Не пересылайте вывод команды. Перейдите к [разделу 7](#s7).

<a id="s4"></a>
## 4. Вариант 2. Внешний PostgreSQL и встроенный Keycloak

<a id="s4-1"></a>
### 4.1. Схема развёртывания

Сначала выполните [общую подготовку](#s2). Для этого варианта нужен внешний сервер PostgreSQL. Встроенный Keycloak хранит свои таблицы в базе UnicNet.

```mermaid
flowchart LR
  U[Браузер] --> F
  subgraph H["Сервер UnicNet"]
    F[Frontend] --> A[Backend]
    A --> V[Vault]
    F --> R[Router]
    F --> L[Logger]
    F --> S[SysLog]
    K["Keycloak"]
  end
  P[("Внешний PostgreSQL")]
  R --> A
  S --> P
  L --> P
  V --> P
  A --> P
  A --> K
  K --> P
```

<a id="s4-2"></a>
### 4.2. Требования к внешнему PostgreSQL

Подготовьте отдельную пустую базу и роль-владельца. Согласуйте постоянный DNS-адрес, порт и правила `pg_hba.conf` для доступа из контейнеров. Адрес `localhost` внутри контейнера указывает на сам контейнер. Имя сервера должно совпадать с сертификатом при `sslmode=verify-full`. Доверие к издателю требуется инициализатору и приложениям. Для встроенного Keycloak проверьте также доверие к сертификату у клиента JDBC.

<a id="s4-3"></a>
### 4.3. Подготовка базы данных и пользователя

Администратор PostgreSQL выполняет команды в `psql` для новой базы:

```sql
CREATE ROLE unicnet_owner LOGIN;
\password unicnet_owner
CREATE DATABASE unicnet OWNER unicnet_owner;
```

Введите пароль по приглашению. Если роль или база уже существуют, проверьте владельца, право создания схем и отсутствие чужих данных. Не создавайте их повторно. Инициализатор не создаёт внешнюю базу и её владельца.

<a id="s4-4"></a>
### 4.4. Проверка подключения к PostgreSQL

С сервера установки выполните проверку, подставив свои параметры:

```bash
psql "host=db.example.internal port=5432 dbname=unicnet user=unicnet_owner sslmode=verify-full" -W -c 'SELECT current_database(), current_user;'
```

Ожидаются имя выделенной базы и роль-владелец. Доступ из контейнерной сети дополнительно проверяется на этапе `database`. При ошибке TLS проверьте доверие к сертификату у каждого клиента.

<a id="s4-5"></a>
### 4.5. Создание файлов конфигурации

```bash
cp examples/external-postgres.env .env
cp examples/external-postgres.json infrastructure.json
chmod 600 .env infrastructure.json
```

<a id="s4-6"></a>
### 4.6. Настройка .env

Откройте `.env` в редакторе. Замените `UNICNET_HOST` и `UNICNET_CIDR` на свои значения. Остальные строки сохраните как в шаблоне.

```dotenv
COMPOSE_PATH_SEPARATOR=|
COMPOSE_FILE=compose.yml|compose.keycloak.yml
UNICNET_VAULT_TAG=rc-init-test-20261026
UNICNET_LOGGER_TAG=prod-20261222
UNICNET_ROUTER_TAG=prod-20261222
UNICNET_SYSLOG_TAG=prod-20261222
UNICNET_BACKEND_TAG=prod-20261222
UNICNET_FRONTEND_TAG=prod-20261222
UNICNET_INIT_TAG=rc-init-test-20261026
UNICNET_HOST=un.example.org
UNICNET_CIDR=192.0.2.0/24
PG_IMAGE_TAG=18
KEYCLOAK_IMAGE_TAG=26.7.0
```

<a id="s4-7"></a>
### 4.7. Настройка infrastructure.json

Замените примеры адресов, имён и все значения `SET_…` в `infrastructure.json`. Сохраните формат JSON.

```json
{
  "postgres": {
    "mode": "external",
    "host": "db.example.internal",
    "port": 5432,
    "database": "unicnet",
    "username": "unicnet_owner",
    "password": "SET_DATABASE_PASSWORD",
    "sslmode": "verify-full"
  },
  "keycloak": {
    "mode": "managed"
  }
}
```

<a id="s4-8"></a>
### 4.8. Загрузка образов и запуск

```bash
docker compose config --quiet
docker compose config --images | sort -u
```

Успешная проверка `config --quiet` ничего не выводит. Ожидается 8 разных образов. При ошибке не переходите к запуску. Скачайте образы после проверки:

```bash
docker compose pull
```

```bash
docker compose up -d
```

<a id="s4-9"></a>
### 4.9. Проверка установки

```bash
docker compose ps -a
docker compose logs --tail 20 verify
```

Дождитесь статуса `healthy` у 7 служб и `Exited (0)` у `prepare`, `database`, `init` и `verify`. В списке есть `keycloak`, контейнер `pg` отсутствует.

<a id="s4-10"></a>
### 4.10. Получение реквизитов первого входа

Откройте `http://un.example.org:8080/`, заменив имя хоста на `UNICNET_HOST`. Логин `admin`. Пароль из поля `password` посмотрите в приватном терминале:

```bash
docker compose cp prepare:/state/initial-admin.json - | tar -xO
```

Для консоли `http://un.example.org:8095/admin/` действуют те же начальные реквизиты. Не пересылайте вывод команды. Перейдите к [разделу 7](#s7).

<a id="s5"></a>
## 5. Вариант 3. Встроенный PostgreSQL и внешний Keycloak

<a id="s5-1"></a>
### 5.1. Схема развёртывания

Сначала выполните [общую подготовку](#s2). PostgreSQL запускает Compose. Данные внешнего Keycloak остаются в его собственной инфраструктуре.

```mermaid
flowchart LR
  U[Браузер] --> F
  subgraph H["Сервер UnicNet"]
    F[Frontend] --> A[Backend]
    A --> V[Vault]
    F --> R[Router]
    F --> L[Logger]
    F --> S[SysLog]
    P[("PostgreSQL")]
  end
  K["Внешний Keycloak"]
  R --> A
  S --> P
  L --> P
  V --> P
  A --> P
  A --> K
```

<a id="s5-2"></a>
### 5.2. Требования к внешнему Keycloak

Администратору Keycloak нужен постоянный адрес, например `https://sso.example.internal`, доступный контейнерам и браузерам. Укажите базовый URL без пути к realm. Проверьте цепочку сертификатов. Для корпоративного CA настройте доверие в образах до установки.

В realm `master` создайте отдельного пользователя `unicnet-service`. Включите запись, задайте постоянный пароль и завершите обязательные действия. Интеграции нужен вход по паролю через `admin-cli`. Убедитесь, что политика SSO его допускает. Для `admin_username` и `admin_password` используйте реквизиты этой записи.

Выберите **один** режим — `create` или `existing`.

<a id="s5-3"></a>
### 5.3. Создание нового realm

Для режима `create` согласуйте свободное имя, например `unicnet`. Выдайте служебной записи роль `create-realm` в `master` на время создания. Не создавайте пустой realm вручную. Инициализатор создаст realm, клиент и начального пользователя. После проверки согласуйте отзыв права создания новых realms с сохранением доступа к созданному realm.

<a id="s5-4"></a>
### 5.4. Использование существующего realm

Для режима `existing` используйте выделенный realm. Инициализатор ожидает готовые настройки:

1. Включите публичный клиент OpenID Connect `FrontUiV2`. Установите **Client authentication = Off**, **Direct access grants = On**, **Standard flow = On**.
2. Укажите **Valid redirect URIs** `http://un.example.org:8080/*` и **Web origins** `http://un.example.org:8080` с фактическим адресом интерфейса.
3. Создайте роли realm `admin`, `superUser`, `user`. Для атрибутов в выделенном realm настройте **Realm settings → User profile → Unmanaged attributes → Admin can edit**.
4. Создайте группу `Administrators`, назначьте роль `admin`, атрибут `access_level=admin` и значение `write` для каждого атрибута: `admin_grants`, `directory_grants`, `runbook_grants`, `map_grants`, `assistant_grants`, `objects_grants`, `arch_schemes_grants`, `arch_approvals_grants`, `cal_grants`, `arch_settings_grants`, `arch_acl_grants`.
5. Создайте активного проверочного пользователя приложения, задайте пароль и добавьте в `Administrators`. Завершите обязательные действия до установки. Внесите данные этого пользователя в `login_username` и `login_password`. Для данного режима право `create-realm` не требуется.

<a id="s5-5"></a>
### 5.5. Настройка прав служебной записи и проверка Keycloak

Для управления целевым realm откройте в `master` пользователя `unicnet-service` и выберите **Role mapping → Assign role → Filter by clients**. Для клиента `unicnet-realm` (или `ИМЯ_REALM-realm`) согласуйте роли `view-realm`, `manage-realm`, `view-clients`, `manage-clients`, `query-clients`, `view-users`, `manage-users`, `query-users`, `query-groups`, `query-realms`. Для `create` проверьте эти права после создания realm. Не выдавайте глобального администратора общего SSO.

Проверьте доступность Keycloak, заменив адрес:

```bash
curl -fsS https://sso.example.internal/realms/master/.well-known/openid-configuration -o /dev/null && echo "Keycloak доступен"
```

В режиме `existing` повторите проверку для целевого realm вместо `master`. Успешный ответ подтверждает доступ к описанию OpenID Connect. Права служебной записи проверит `init`, вход пользователя — `verify`.

<a id="s5-6"></a>
### 5.6. Создание файлов конфигурации

```bash
cp examples/external-keycloak.env .env
cp examples/external-keycloak.json infrastructure.json
chmod 600 .env infrastructure.json
```

<a id="s5-7"></a>
### 5.7. Настройка .env

Откройте `.env` в редакторе. Замените `UNICNET_HOST` и `UNICNET_CIDR` на свои значения. Остальные строки сохраните как в шаблоне.

```dotenv
COMPOSE_PATH_SEPARATOR=|
COMPOSE_FILE=compose.yml|compose.pg.yml
UNICNET_VAULT_TAG=rc-init-test-20261026
UNICNET_LOGGER_TAG=prod-20261222
UNICNET_ROUTER_TAG=prod-20261222
UNICNET_SYSLOG_TAG=prod-20261222
UNICNET_BACKEND_TAG=prod-20261222
UNICNET_FRONTEND_TAG=prod-20261222
UNICNET_INIT_TAG=rc-init-test-20261026
UNICNET_HOST=un.example.org
UNICNET_CIDR=192.0.2.0/24
PG_IMAGE_TAG=18
KEYCLOAK_IMAGE_TAG=26.7.0
```

<a id="s5-8"></a>
### 5.8. Настройка infrastructure.json

Замените примеры адресов, имён и все значения `SET_…` в `infrastructure.json`. Сохраните формат JSON. Пример для режима `existing`:

```json
{
  "postgres": {
    "mode": "managed"
  },
  "keycloak": {
    "mode": "external",
    "url": "https://sso.example.internal",
    "realm_mode": "existing",
    "realm": "unicnet",
    "client": "FrontUiV2",
    "admin_username": "unicnet-service",
    "admin_password": "SET_SERVICE_PASSWORD",
    "login_username": "existing-un-admin",
    "login_password": "SET_UN_ADMIN_PASSWORD"
  }
}
```

Для режима `create` замените только значение поля `keycloak` следующим объектом, подставив адрес и реквизиты службы. Поля `login_username` и `login_password` в этом режиме отсутствуют.

```json
{
  "mode": "external",
  "url": "https://sso.example.internal",
  "realm_mode": "create",
  "realm": "unicnet",
  "client": "FrontUiV2",
  "admin_username": "unicnet-service",
  "admin_password": "SET_SERVICE_PASSWORD"
}
```

<a id="s5-9"></a>
### 5.9. Загрузка образов и запуск

```bash
docker compose config --quiet
docker compose config --images | sort -u
```

Успешная проверка `config --quiet` ничего не выводит. Ожидается 8 разных образов. При ошибке не переходите к запуску. Скачайте образы после проверки:

```bash
docker compose pull
```

```bash
docker compose up -d
```

<a id="s5-10"></a>
### 5.10. Проверка установки и авторизации

```bash
docker compose ps -a
docker compose logs --tail 20 verify
```

Дождитесь статуса `healthy` у 7 служб и `Exited (0)` у `prepare`, `database`, `init` и `verify`. В списке есть `pg`, контейнер `keycloak` отсутствует.

Откройте `http://un.example.org:8080/`, заменив имя хоста на `UNICNET_HOST`. Для `existing` войдите проверочным пользователем из `login_username` и `login_password`. Для `create` используйте `admin` и пароль из поля `password`. Только для `create` получите его в приватном терминале:

```bash
docker compose cp prepare:/state/initial-admin.json - | tar -xO
```

Не пересылайте вывод команды. Перейдите к [разделу 7](#s7).

<a id="s6"></a>
## 6. Вариант 4. Внешние PostgreSQL и Keycloak

<a id="s6-1"></a>
### 6.1. Схема развёртывания

Сначала выполните [общую подготовку](#s2). Для этого варианта нужен внешний сервер PostgreSQL. Данные внешнего Keycloak остаются в его собственной инфраструктуре.

```mermaid
flowchart LR
  U[Браузер] --> F
  subgraph H["Сервер UnicNet"]
    F[Frontend] --> A[Backend]
    A --> V[Vault]
    F --> R[Router]
    F --> L[Logger]
    F --> S[SysLog]
  end
  P[("Внешний PostgreSQL")]
  K["Внешний Keycloak"]
  R --> A
  S --> P
  L --> P
  V --> P
  A --> P
  A --> K
```

<a id="s6-2"></a>
### 6.2. Подготовка внешнего PostgreSQL

Подготовьте отдельную пустую базу и роль-владельца. Согласуйте постоянный DNS-адрес, порт и правила `pg_hba.conf` для доступа из контейнеров. Адрес `localhost` внутри контейнера указывает на сам контейнер. Имя сервера должно совпадать с сертификатом при `sslmode=verify-full`. Доверие к издателю требуется инициализатору и приложениям.

Администратор PostgreSQL выполняет команды в `psql` для новой базы:

```sql
CREATE ROLE unicnet_owner LOGIN;
\password unicnet_owner
CREATE DATABASE unicnet OWNER unicnet_owner;
```

Введите пароль по приглашению. Если роль или база уже существуют, проверьте владельца, право создания схем и отсутствие чужих данных. Не создавайте их повторно. Инициализатор не создаёт внешнюю базу и её владельца.

<a id="s6-3"></a>
### 6.3. Подготовка внешнего Keycloak

Администратору Keycloak нужен постоянный адрес, например `https://sso.example.internal`, доступный контейнерам и браузерам. Укажите базовый URL без пути к realm. Проверьте цепочку сертификатов. Для корпоративного CA настройте доверие в образах до установки.

В realm `master` создайте отдельного пользователя `unicnet-service`. Включите запись, задайте постоянный пароль и завершите обязательные действия. Интеграции нужен вход по паролю через `admin-cli`. Убедитесь, что политика SSO его допускает. Для `admin_username` и `admin_password` используйте реквизиты этой записи.

Выберите **один** режим — `create` или `existing`.

**Новый realm**

Для режима `create` согласуйте свободное имя, например `unicnet`. Выдайте служебной записи роль `create-realm` в `master` на время создания. Не создавайте пустой realm вручную. Инициализатор создаст realm, клиент и начального пользователя. После проверки согласуйте отзыв права создания новых realms с сохранением доступа к созданному realm.

**Существующий realm**

Для режима `existing` используйте выделенный realm. Инициализатор ожидает готовые настройки:

1. Включите публичный клиент OpenID Connect `FrontUiV2`. Установите **Client authentication = Off**, **Direct access grants = On**, **Standard flow = On**.
2. Укажите **Valid redirect URIs** `http://un.example.org:8080/*` и **Web origins** `http://un.example.org:8080` с фактическим адресом интерфейса.
3. Создайте роли realm `admin`, `superUser`, `user`. Для атрибутов в выделенном realm настройте **Realm settings → User profile → Unmanaged attributes → Admin can edit**.
4. Создайте группу `Administrators`, назначьте роль `admin`, атрибут `access_level=admin` и значение `write` для каждого атрибута: `admin_grants`, `directory_grants`, `runbook_grants`, `map_grants`, `assistant_grants`, `objects_grants`, `arch_schemes_grants`, `arch_approvals_grants`, `cal_grants`, `arch_settings_grants`, `arch_acl_grants`.
5. Создайте активного проверочного пользователя приложения, задайте пароль и добавьте в `Administrators`. Завершите обязательные действия до установки. Внесите данные этого пользователя в `login_username` и `login_password`. Для данного режима право `create-realm` не требуется.

**Права служебной записи**

Для управления целевым realm откройте в `master` пользователя `unicnet-service` и выберите **Role mapping → Assign role → Filter by clients**. Для клиента `unicnet-realm` (или `ИМЯ_REALM-realm`) согласуйте роли `view-realm`, `manage-realm`, `view-clients`, `manage-clients`, `query-clients`, `view-users`, `manage-users`, `query-users`, `query-groups`, `query-realms`. Для `create` проверьте эти права после создания realm. Не выдавайте глобального администратора общего SSO.

<a id="s6-4"></a>
### 6.4. Проверка доступности внешних служб

С сервера установки выполните проверку, подставив свои параметры:

```bash
psql "host=db.example.internal port=5432 dbname=unicnet user=unicnet_owner sslmode=verify-full" -W -c 'SELECT current_database(), current_user;'
```

Ожидаются имя выделенной базы и роль-владелец. Доступ из контейнерной сети дополнительно проверяется на этапе `database`. При ошибке TLS проверьте доверие к сертификату у каждого клиента.

Проверьте доступность Keycloak, заменив адрес:

```bash
curl -fsS https://sso.example.internal/realms/master/.well-known/openid-configuration -o /dev/null && echo "Keycloak доступен"
```

В режиме `existing` повторите проверку для целевого realm вместо `master`. Успешный ответ подтверждает доступ к описанию OpenID Connect. Права служебной записи проверит `init`, вход пользователя — `verify`.

<a id="s6-5"></a>
### 6.5. Создание файлов конфигурации

```bash
cp examples/external-both.env .env
cp examples/external-both.json infrastructure.json
chmod 600 .env infrastructure.json
```

<a id="s6-6"></a>
### 6.6. Настройка .env

Откройте `.env` в редакторе. Замените `UNICNET_HOST` и `UNICNET_CIDR` на свои значения. Остальные строки сохраните как в шаблоне.

```dotenv
COMPOSE_PATH_SEPARATOR=|
COMPOSE_FILE=compose.yml
UNICNET_VAULT_TAG=rc-init-test-20261026
UNICNET_LOGGER_TAG=prod-20261222
UNICNET_ROUTER_TAG=prod-20261222
UNICNET_SYSLOG_TAG=prod-20261222
UNICNET_BACKEND_TAG=prod-20261222
UNICNET_FRONTEND_TAG=prod-20261222
UNICNET_INIT_TAG=rc-init-test-20261026
UNICNET_HOST=un.example.org
UNICNET_CIDR=192.0.2.0/24
PG_IMAGE_TAG=18
KEYCLOAK_IMAGE_TAG=26.7.0
```

<a id="s6-7"></a>
### 6.7. Настройка infrastructure.json

Замените примеры адресов, имён и все значения `SET_…` в `infrastructure.json`. Сохраните формат JSON. Пример для режима `existing`:

```json
{
  "postgres": {
    "mode": "external",
    "host": "db.example.internal",
    "port": 5432,
    "database": "unicnet",
    "username": "unicnet_owner",
    "password": "SET_DATABASE_PASSWORD",
    "sslmode": "verify-full"
  },
  "keycloak": {
    "mode": "external",
    "url": "https://sso.example.internal",
    "realm_mode": "existing",
    "realm": "unicnet",
    "client": "FrontUiV2",
    "admin_username": "unicnet-service",
    "admin_password": "SET_SERVICE_PASSWORD",
    "login_username": "existing-un-admin",
    "login_password": "SET_UN_ADMIN_PASSWORD"
  }
}
```

Для режима `create` замените только значение поля `keycloak` следующим объектом, подставив адрес и реквизиты службы. Поля `login_username` и `login_password` в этом режиме отсутствуют.

```json
{
  "mode": "external",
  "url": "https://sso.example.internal",
  "realm_mode": "create",
  "realm": "unicnet",
  "client": "FrontUiV2",
  "admin_username": "unicnet-service",
  "admin_password": "SET_SERVICE_PASSWORD"
}
```

<a id="s6-8"></a>
### 6.8. Загрузка образов и запуск

```bash
docker compose config --quiet
docker compose config --images | sort -u
```

Успешная проверка `config --quiet` ничего не выводит. Ожидается 7 разных образов. При ошибке не переходите к запуску. Скачайте образы после проверки:

```bash
docker compose pull
```

```bash
docker compose up -d
```

<a id="s6-9"></a>
### 6.9. Проверка установки и авторизации

```bash
docker compose ps -a
docker compose logs --tail 20 verify
```

Дождитесь статуса `healthy` у 6 служб и `Exited (0)` у `prepare`, `database`, `init` и `verify`. Контейнеры `pg` и `keycloak` отсутствуют.

Откройте `http://un.example.org:8080/`, заменив имя хоста на `UNICNET_HOST`. Для `existing` войдите проверочным пользователем из `login_username` и `login_password`. Для `create` используйте `admin` и пароль из поля `password`. Только для `create` получите его в приватном терминале:

```bash
docker compose cp prepare:/state/initial-admin.json - | tar -xO
```

Не пересылайте вывод команды. Перейдите к [разделу 7](#s7).

<a id="login"></a>
<a id="s7"></a>
## 7. Проверка работоспособности

<a id="s7-1"></a>
### 7.1. Проверка состояния контейнеров

```bash
docker compose ps -a
docker compose logs --tail 20 verify
```

`Created` и `health: starting` возможны при первом запуске. Подождите и повторите проверку. Успешный результат — четыре задания с кодом 0 и все постоянные службы в состоянии `healthy`. В журнале `verify` найдите сообщение:

```text
UnicNet готов: HTTP, первый вход и закрытый bootstrap проверены.
```

<a id="s7-2"></a>
### 7.2. Проверка инициализации Vault

```bash
docker compose logs --tail 20 init
```

Ожидается сообщение об успешной инициализации и закрытом Bootstrap API Vault. При первом запуске `init` записывает секреты и проверяет результат. Не загружайте их повторно вручную.

<a id="s7-3"></a>
### 7.3. Проверка лицензии

Убедитесь, что `prepare` завершилось с кодом 0. После входа проверьте доступность оплаченных модулей и отсутствие сообщения об отсутствии активной лицензии. Успешный запуск контейнеров сам по себе не подтверждает состав лицензии.

<a id="s7-4"></a>
### 7.4. Проверка веб-интерфейса

Войдите в UnicNet, откройте **Настройки системы → Главная**. Для этой поставки ожидается версия `12/22/2026`. Проверьте Backend, Logger, SysLog и доступ к разделу пользователей. При первом запуске `verify` также проверяет вход администратора и доступ к ролям.

<a id="s7-5"></a>
### 7.5. Проверка доступности сервисов

Выполните на сервере установки:

```bash
curl -fsS http://127.0.0.1:8080/ -o /dev/null && echo "Frontend OK"
curl -fsS http://127.0.0.1:30111/health/ready
curl -fsS http://127.0.0.1:8001/health/live
docker compose ps router logger vault
```

Для встроенного Keycloak проверьте `http://127.0.0.1:8095/realms/unicnet/.well-known/openid-configuration` с сервера. Для внешнего используйте URL своей службы и имя realm. Если интерфейс открывается только на сервере, проверьте DNS и доступ к TCP 8080 с компьютера пользователя.

<a id="s7-6"></a>
### 7.6. Проверка SysLog

На главной странице найдите **Логи устройств**. На пустой базе ожидается счётчик `0`. Откройте раздел и нажмите **Показать**. После успешного запроса при отсутствии устройств слева может оставаться `Loading...`. Для проверки посмотрите журнал `docker compose logs --tail 100 syslog`. Ожидается HTTP 200 для `/api/syslog/count` и 200 либо 204 для `/api/syslog/query`. Приём событий проверяется отдельно отправкой события с подключённого устройства.

<a id="s8"></a>
## 8. Эксплуатация

<a id="s8-1"></a>
### 8.1. Остановка и запуск

Для остановки используйте:

```bash
docker compose stop
```

Для запуска из того же каталога:

```bash
docker compose up -d
docker compose ps -a
```

Сохраните имя проекта, файлы и тома. Не выполняйте `docker compose down -v`, эта команда удалит тома с данными.

<a id="s8-2"></a>
### 8.2. Изменение CIDR через Vault

Измените только `UNICNET_CIDR` в действующем `.env`. Запланируйте короткий перерыв в работе Router.

```bash
docker compose config --quiet
docker compose up -d
docker compose logs --tail 12 init verify
docker compose ps -a
```

В журнале `init` проверьте сообщение «Vault: Router__Cidr подтверждён» и новое значение сети. Дождитесь готовности Router. Диапазон задачи «Дискаверинг» задаётся отдельно в Runbook. Для возврата укажите прежнюю сеть и повторите команды. Если операция прервалась, завершите её с прежним или новым значением. При конфликте с третьим значением в Vault обратитесь к администратору.

<a id="s8-3"></a>
### 8.3. Изменение паролей

Во встроенном Keycloak выберите нужный realm, откройте **Users → пользователь → Credentials → Reset password**. Учётные записи `admin` в `master` и `unicnet` независимы. Файл `initial-admin.json` не отражает последующую смену пароля. До отключения начальной записи добавьте персонального администратора в `Administrators` и проверьте его вход. Для внешнего Keycloak следуйте процедуре владельца SSO. Пароли БД и служебных записей меняйте согласованно с настройками приложений и Vault.

<a id="s8-4"></a>
### 8.4. Обновление лицензии

Инициализатор проверяет контрольную сумму лицензии настроенного стенда. Простая подмена `license.txt` приводит к ошибке `prepare`. До замены получите у поставщика процедуру для установленной версии. Не удаляйте состояние инициализатора.

<a id="s8-5"></a>
### 8.5. Обновление токена реестра

Замените `registry-token.txt` файлом поставщика и выполните под тем же пользователем ОС:

```bash
chmod 600 registry-token.txt
docker login --username oauth --password-stdin cr.yandex < registry-token.txt
```

Ожидается `Login Succeeded`. Перезапуск приложений не требуется.

<a id="s8-6"></a>
### 8.6. Обновление Docker-образов

Сделайте резервную копию. Согласуйте совместимые версии и порядок миграции. Измените в рабочем `.env` только нужные теги. Не заменяйте его шаблоном.

```bash
docker compose config --images | sort -u
docker compose pull
```

Если отдельная миграция не требуется, выполните `docker compose up -d` и повторите [проверки](#s7). Обновление инициализатора требует проверки совместимости с `entrypoints/bootstrap.py`. После миграции базы возврата старого тега может быть недостаточно.

<a id="s8-7"></a>
### 8.7. Резервное копирование и восстановление

До изменений согласуйте окно обслуживания. Сохраните согласованные копии базы PostgreSQL, всех томов проекта, `.env`, `infrastructure.json`, `frontend-settings.json`, лицензии, ключей и файлов поставки. Инвентаризация томов:

```bash
docker compose config --volumes
```

Для стандартного встроенного PostgreSQL создайте логическую копию базы и проверьте чтение её оглавления:

```bash
umask 077
backup="unicnet-$(date +%Y%m%d-%H%M%S).dump"
docker compose exec -T pg pg_dump -U unicnet -d unicnet -Fc > "$backup" &&
  docker compose exec -T pg pg_restore -l < "$backup"
```

Убедитесь, что команда вывела список объектов без ошибок. Этот дамп не содержит тома инициализатора и ключи. Для внешних служб копирование выполняют их администраторы. Храните резервные копии в защищённом месте вне сервера.

Восстановление сначала проверьте на отдельном стенде с теми же версиями. Восстановите согласованный набор настроек, томов и БД по процедуре владельца инфраструктуры. После запуска выполните проверки раздела 7 и сравните данные. Автоматическое восстановление в поставку не входит.

<a id="s9"></a>
## 9. Диагностика и устранение неисправностей

<a id="s9-1"></a>
### 9.1. Ошибки загрузки образов

При `401 Unauthorized` повторите [вход в реестр](#s2-4) под пользователем, который запускает Compose. При `manifest unknown` сравните `docker compose config --images` с [таблицей версий](#s2-6). При тайм-ауте проверьте доступ Docker к реестру и DNS.

<a id="s9-2"></a>
### 9.2. Ошибки подключения к PostgreSQL

Проверьте журнал `database`, а при встроенной БД также `pg`. Для внешней базы сверьте порт, DNS, правила доступа, пароль, TLS и права владельца. При отказе проверки принадлежности базы выясните, кто использует её. Не очищайте базу.

<a id="s9-3"></a>
### 9.3. Ошибки авторизации Keycloak

Проверьте `init`, `verify` и `backend`. Уточните realm, доступность клиента, Direct access grants, роли, атрибуты и обязательные действия пользователя. При внешнем Keycloak проверьте отдельно пользователя `master/admin-cli` и прикладную запись. Встроенный Keycloak проверяйте через `docker compose logs --tail 100 keycloak`.

<a id="s9-4"></a>
### 9.4. Ошибки инициализации Vault

Проверьте `prepare`, `database`, `vault` и `init` в таком порядке. Если изменились установочные параметры, сравните файлы с резервной копией. При отсутствии обязательного секрета не включайте bootstrap и не удаляйте тома. При HTTP 401 от SysLog проверьте комплектность `entrypoints/` и согласованность версий.

<a id="s9-5"></a>
### 9.5. Ошибки лицензирования

Проверьте расположение, права чтения и непустое содержимое `license.txt`. В файле должна быть одна строка без кавычек. Уточните у поставщика срок действия и состав модулей. Не включайте текст лицензии в обращение.

<a id="s9-6"></a>
### 9.6. Просмотр журналов контейнеров

```bash
docker compose ps -a
docker compose logs --tail 100 prepare database vault init verify
docker compose logs --tail 100 frontend backend router logger syslog
```

Укажите в обращении выбранный вариант, версии образов и шаг с ошибкой. Удалите из фрагментов журналов пароли, токены и персональные данные. Не отправляйте полный вывод `docker compose config` и содержимое рабочих файлов.
