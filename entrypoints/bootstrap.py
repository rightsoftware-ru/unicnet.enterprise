"""Compose initializer based on unicnetinit:rc-init-test-20261026, with Router CIDR updates."""
import argparse
import base64
import contextlib
import hashlib
import hmac
import importlib.util
import ipaddress
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.parse
import uuid

LEGACY = Path(os.environ.get("UNICNET_LEGACY", "/opt/legacy"))
spec = importlib.util.spec_from_file_location("legacy_installer", LEGACY / "deploy-unicnet.py")
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
STATE = Path("/state")
CONFIGS = Path("/configs")
INPUT = Path("/input")
FRONTEND = Path("/frontend")
REALM = Path("/realm")
ROUTER = "UnicNet.Router"
CIDR = "Router__Cidr"


def write_private(path, text, uid=0):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.chmod(temporary, 0o600)
    if hasattr(os, "chown"):
        os.chown(temporary, uid, uid)
    temporary.replace(path)


def shell_env(values):
    # Shell literals; never evaluate user values as commands or expand $ in passwords.
    return "".join(key + "='" + str(value).replace("'", "'\"'\"'") + "'\n" for key, value in values.items())


def token(owner, settings):
    if owner not in legacy.OWNERS:
        raise legacy.DeployError("Unknown Vault owner.")
    encode = lambda value: base64.urlsafe_b64encode(value).rstrip(b"=")
    claims = {"iss": settings["VAULT_JWT_ISSUER"], "aud": settings["VAULT_JWT_AUDIENCE"], "exp": int(time.time()) + 900,
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name": owner,
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/serialnumber": str(uuid.uuid4()),
        "http://schemas.microsoft.com/ws/2008/06/identity/claims/role": "Service"}
    data = encode(b'{"alg":"HS256","typ":"JWT"}') + b"." + encode(json.dumps(claims).encode())
    return (data + b"." + encode(hmac.new(settings["VAULT_JWT_SIGNING_KEY"].encode(), data, hashlib.sha256).digest())).decode()


def read_settings():
    return json.loads((STATE / "settings.json").read_text(encoding="utf-8"))


def fingerprint(inputs):
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def network(value):
    try:
        return str(ipaddress.ip_network(value, strict=False))
    except ValueError:
        raise legacy.DeployError("Некорректный UNICNET_CIDR. Проверьте адрес и длину префикса.") from None


def plan_change(previous, inputs):
    """Prove that the original fingerprint differs only by CIDR, including on legacy volumes."""
    old = previous["values"][ROUTER][CIDR]
    original = previous.get("cidr_input", old)
    if fingerprint(dict(inputs, cidr=original)) != previous["fingerprint"]:
        # Older releases kept only the normalized network. Learn a noncanonical
        # original input only when the complete original fingerprint matches.
        if fingerprint(inputs) != previous["fingerprint"] or network(inputs["cidr"]) != old:
            raise legacy.DeployError("Допустимо менять только UNICNET_CIDR. Проверьте исходные параметры и лицензию.")
    pending = previous.get("cidr_pending")
    desired = network(inputs["cidr"])
    if pending and desired not in (old, pending):
        raise legacy.DeployError("Сначала завершите предыдущее изменение CIDR или верните прежнюю сеть.")
    return pending or (desired if desired != old else None)


def prepare():
    work = STATE / "work"
    work.mkdir(parents=True, exist_ok=True)
    legacy.ROOT = work
    license_value = (INPUT / "license.txt").read_text(encoding="utf-8-sig").strip()
    infra = legacy.infrastructure(INPUT / "infrastructure.json")
    for name, variable in (("postgres", "UNICNET_PG_MODE"), ("keycloak", "UNICNET_KC_MODE")):
        if infra[name]["mode"] != os.environ.get(variable, "external"):
            raise legacy.DeployError(f"Режим {name} не совпал с выбранными compose-файлами. Проверьте COMPOSE_FILE и infrastructure.json.")
    inputs = {"host": os.environ.get("UNICNET_HOST", "localhost"), "cidr": os.environ.get("UNICNET_CIDR", "10.20.0.0/24"),
              "tag": os.environ.get("UNICNET_IMAGE_TAG", "rc-init-test"), "infrastructure": infra,
              "license_hash": hashlib.sha256(license_value.encode()).hexdigest()}
    desired = network(inputs["cidr"])
    journal_path = STATE / "journal.json"
    journal = json.loads(journal_path.read_text(encoding="utf-8")) if journal_path.exists() else {}
    pending = plan_change(read_settings(), inputs) if journal.get("configured") else None
    write_private(work / "license.txt", license_value)
    legacy.read_license()
    # Write infrastructure before init. Generated keys/passwords are retained on retries.
    legacy.atomic_json(work / "infrastructure.json", infra)
    if not (work / ".env").exists():
        shutil.copyfile(LEGACY / "vault-values.example.json", work / "vault-values.example.json")
        with contextlib.redirect_stdout(io.StringIO()):
            legacy.initialize(argparse.Namespace(host=inputs["host"], cidr=inputs["cidr"], tag=inputs["tag"], infrastructure=None))
    env = dict(line.split("=", 1) for line in (work / ".env").read_text(encoding="utf-8").splitlines() if "=" in line)
    env = {key: value.strip("'") for key, value in env.items()}
    pg = infra["postgres"] if infra["postgres"]["mode"] == "external" else {
        "host": "pg", "port": 5432, "database": env["POSTGRES_DB"], "username": env["POSTGRES_USER"],
        "password": env["POSTGRES_PASSWORD"], "sslmode": "disable"}
    previous = read_settings() if (STATE / "settings.json").exists() else None
    identity = {"host": inputs["host"], "database": pg["database"], "user": pg["username"],
                "modes": [infra[k]["mode"] for k in ("postgres", "keycloak")], "realm": infra["keycloak"].get("realm", "unicnet")}
    if previous and previous["identity"] != identity:
        raise legacy.DeployError("После подготовки нельзя менять host, базу, пользователя, realm или режим инфраструктуры.")
    values = json.loads((work / "vault-values.json").read_text(encoding="utf-8"))
    kc = infra["keycloak"]
    for owner, settings in values.items():
        for name in list(settings):
            if name == "Storage__ConnectionString":
                settings[name] = legacy.connection_string(pg, owner)
            elif name.endswith("Keycloak__Url"):
                settings[name] = kc["url"].rstrip("/") + "/" if kc["mode"] == "external" else "http://keycloak:8080/"
            elif name.endswith("Keycloak__Admin__Username"):
                settings[name] = kc.get("admin_username", "unicnet-service")
            elif name.endswith("Keycloak__Admin__Password"):
                settings[name] = kc.get("admin_password", env["KEYCLOAK_ADMIN_PASSWORD"])
            elif name == "Router__Cidr":
                settings[name] = desired
        if owner in ("UnicNet.Router", "UnicNet.Backend", "UNFrontV2"):
            settings["UniCommLicenseData"] = license_value
    settings = {"env": env, "values": values, "postgres": pg, "infrastructure": infra,
                "fingerprint": fingerprint(inputs), "cidr_input": inputs["cidr"], "identity": identity}
    if pending:
        # Keep the last confirmed value until the Vault read-back succeeds.
        settings["values"][ROUTER][CIDR] = previous["values"][ROUTER][CIDR]
        settings["cidr_pending"] = pending
    legacy.atomic_json(STATE / "settings.json", settings)
    common = {"ASPNETCORE_ENVIRONMENT": "Production", "ASPNETCORE_HTTP_PORTS": "8080", "UniCommLicenseData": license_value,
        "Vault__Url": "http://vault:8080/", "Vault__Jwt__SigningKey": env["VAULT_JWT_SIGNING_KEY"],
        "Vault__Jwt__Issuer": env["VAULT_JWT_ISSUER"], "Vault__Jwt__Audience": env["VAULT_JWT_AUDIENCE"]}
    for name in legacy.APPS:
        service = dict(common)
        if name == "vault":
            service.update(Storage__ConnectionString=legacy.connection_string(pg, "Unic.Vault"), Storage__Schema="unicomm",
                           Vault__Bootstrap__Enabled="false", UseScalar="true")
        if name == "backend":
            for prefix in ("Jwt", "Backend__Jwt"):
                for field in ("SigningKey", "Issuer", "Audience"):
                    service[prefix + "__" + field] = common["Vault__Jwt__" + field]
            service["Keycloak__ApplicationJwt__SigningKey"] = env["VAULT_JWT_SIGNING_KEY"]
        write_private(CONFIGS / name / "service.env", shell_env(service), 1654)
    write_private(CONFIGS / "pg/service.env", shell_env({"POSTGRES_DB": env["POSTGRES_DB"], "POSTGRES_USER": env["POSTGRES_USER"],
        "POSTGRES_PASSWORD": env["POSTGRES_PASSWORD"], "PGDATA": "/var/lib/postgresql/18/docker"}))
    if kc["mode"] == "managed":
        kc_env = {"KC_BOOTSTRAP_ADMIN_USERNAME": env["KEYCLOAK_BOOTSTRAP_ADMIN"], "KC_BOOTSTRAP_ADMIN_PASSWORD": env["KEYCLOAK_BOOTSTRAP_PASSWORD"],
            "KC_DB": "postgres", "KC_DB_URL": f"jdbc:postgresql://{pg['host']}:{pg['port']}/{pg['database']}?sslmode={pg['sslmode']}",
            "KC_DB_USERNAME": pg["username"], "KC_DB_PASSWORD": pg["password"], "KC_HTTP_ENABLED": "true", "KC_HEALTH_ENABLED": "true",
            "KC_HOSTNAME": env["KEYCLOAK_PUBLIC_URL"], "UNICNET_SERVICE_USERNAME": "unicnet-service", "UNICNET_SERVICE_PASSWORD": env["KEYCLOAK_ADMIN_PASSWORD"]}
        write_private(CONFIGS / "keycloak/service.env", shell_env(kc_env), 1000)
        write_private(REALM / "unicnet-realm.json", (work / "keycloak-import/unicnet-realm.json").read_text(encoding="utf-8"), 1000)
    for path in (FRONTEND / "keyring",):
        path.mkdir(parents=True, exist_ok=True)
        if hasattr(os, "chown"):
            os.chown(path, 1654, 1654)
    frontend = FRONTEND / "front.adm.cfg"
    json.loads(frontend.read_text(encoding="utf-8"))
    if hasattr(os, "chown"):
        os.chown(frontend, 1654, 1654)
    os.chmod(frontend, 0o600)
    shutil.copyfile(work / "initial-admin.json", STATE / "initial-admin.json")
    os.chmod(STATE / "initial-admin.json", 0o600)
    print("Подготовка завершена. Секреты созданы в volumes и не выводятся.", flush=True)


class Setup(legacy.Deployment):
    def __init__(self):
        legacy.ROOT = STATE / "work"
        self.settings = read_settings()
        self.infra = self.settings["infrastructure"]
        self.values = self.settings["values"]
        self.initial_admin = json.loads((STATE / "initial-admin.json").read_text(encoding="utf-8"))
        kc = self.infra["keycloak"]
        if kc.get("realm_mode") == "existing":
            self.initial_admin.update(username=kc["login_username"], password=kc["login_password"])
        self.state_path = STATE / "journal.json"
        self.state = json.loads(self.state_path.read_text(encoding="utf-8")) if self.state_path.exists() else {}
        self.vault_url = "http://vault:8080"
        self.config = {"services": {"keycloak": {"environment": {
            "KC_BOOTSTRAP_ADMIN_USERNAME": self.settings["env"]["KEYCLOAK_BOOTSTRAP_ADMIN"],
            "KC_BOOTSTRAP_ADMIN_PASSWORD": self.settings["env"]["KEYCLOAK_BOOTSTRAP_PASSWORD"]}}}}

    def keycloak_base(self):
        return self.infra["keycloak"]["url"].rstrip("/") if self.infra["keycloak"]["mode"] == "external" else "http://keycloak:8080"

    def command(self, *args, **kwargs):
        raise legacy.DeployError("[ERR:D021AE09] Keycloak не готов к настройке. Проверьте логи keycloak и доступ служебной записи.")

    def request(self, path, **kwargs):
        if kwargs.pop("bootstrap", False):
            owner = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)["username"][0]
            return 200, token(owner, self.settings["env"])
        if kwargs.get("base") == "http://127.0.0.1:30111":
            kwargs["base"] = "http://backend:8080"
        return super().request(path, **kwargs)

    def postgres_settings(self):
        return self.settings["postgres"]

    def pg_command(self, tool, *args, output=None):
        pg = self.postgres_settings()
        env = dict(os.environ, PGHOST=pg["host"], PGPORT=str(pg.get("port", 5432)), PGDATABASE=pg["database"],
                   PGUSER=pg["username"], PGPASSWORD=pg["password"], PGSSLMODE=pg.get("sslmode", "verify-full"), PGCONNECT_TIMEOUT="15")
        result = subprocess.run([tool, *args], env=env, capture_output=True, timeout=60)
        if result.returncode:
            raise legacy.DeployError("[ERR:6F92BC10] PostgreSQL: проверьте подключение, TLS и права. Реквизиты скрыты.")
        return result.stdout.decode().strip()

    def claim_database(self):
        # Use the same ownership marker for managed and external dedicated databases.
        mode = self.infra["postgres"]["mode"]
        try:
            self.infra["postgres"]["mode"] = "external"
            self.claim_external_database()
        finally:
            self.infra["postgres"]["mode"] = mode

    def apply_cidr(self, names):
        pending = self.settings.get("cidr_pending")
        if not pending:
            return
        desired = network(self.settings["cidr_input"])
        old = self.values[ROUTER][CIDR]
        secret_id = names[CIDR]
        path = "/api/Secrets/" + urllib.parse.quote(secret_id, safe="")
        auth = token(ROUTER, self.settings["env"])

        def read():
            status, result = self.request(path + "/data", token=auth)
            if status != 200 or not isinstance(result, dict) or not isinstance(result.get("data"), str):
                raise legacy.DeployError("Vault: не удалось прочитать Router__Cidr.")
            return result["data"]

        current = read()
        if current not in (old, pending) or desired not in (old, pending):
            raise legacy.DeployError("Vault: конфликт Router__Cidr. Значение не перезаписано.")
        if current != desired:
            payload = {"id": secret_id, "name": CIDR, "type": "ApiKey", "data": desired,
                       "metadata": {}, "tags": ["configuration"]}
            status, _ = self.request(path, token=auth, data=payload, method="PUT")
            if status not in (200, 201, 204) or read() != desired:
                raise legacy.DeployError("Vault: изменение Router__Cidr не подтверждено. Повторите запуск.")
        self.values[ROUTER][CIDR] = desired
        del self.settings["cidr_pending"]
        legacy.atomic_json(STATE / "settings.json", self.settings)
        print(f"Vault: Router__Cidr подтверждён: {desired}.", flush=True)

    def run(self):
        if os.environ["UNICNET_CIDR"] != self.settings["cidr_input"]:
            raise legacy.DeployError("UNICNET_CIDR изменился после prepare. Повторите docker compose up -d.")
        self.stage("Принадлежность базы", self.claim_database)
        self.wait(self.vault_url, legacy.TOKEN_PATH, expected=404)
        if not self.state.get("configured"):
            self.stage("Keycloak", self.setup_keycloak)
            self.stage("Настройки Vault", self.seed)
            self.state["configured"] = True
            self.save_state()
        else:
            # Do not reseed or require the initial user's old password on subsequent boots.
            router_names = None
            for owner, settings in self.values.items():
                status, names = self.request("/api/Secrets/names", token=token(owner, self.settings["env"]))
                if status != 200 or not isinstance(names, dict) or not set(settings).issubset(names):
                    raise legacy.DeployError(f"Vault: не найдены обязательные настройки {owner}; повторное заполнение запрещено.")
                if owner == ROUTER:
                    router_names = names
            if not router_names or not router_names.get(CIDR):
                raise legacy.DeployError("Vault: нет Router__Cidr.")
            self.apply_cidr(router_names)
        print("Инициализация завершена. Bootstrap API Vault закрыт. Можно запускать приложения.", flush=True)

    def verify(self):
        for name in ("backend", "router", "frontend"):
            self.wait("http://" + name + ":8080", "/health/ready")
        self.wait("http://syslog:8080", "/health/live")
        self.wait(self.vault_url, legacy.TOKEN_PATH, expected=404)
        if not self.state.get("complete"):
            self.verify_initial_login()
        self.state["complete"] = True
        self.save_state()
        print("UnicNet готов: HTTP, первый вход и закрытый bootstrap проверены.", flush=True)


def main():
    try:
        action = sys.argv[1] if len(sys.argv) > 1 else "init"
        STATE.mkdir(parents=True, exist_ok=True)
        legacy.ROOT = STATE
        # Shared volume lock also protects against two manually started init jobs.
        with legacy.deployment_lock():
            if action == "prepare":
                prepare()
            elif action == "init":
                Setup().run()
            elif action == "database":
                Setup().claim_database()
            elif action == "verify":
                Setup().verify()
            else:
                raise legacy.DeployError("Unknown initializer action.")
        return 0
    except (legacy.DeployError, OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        print("[ERR:BA51F032] " + (str(error) if isinstance(error, legacy.DeployError) else type(error).__name__ + ": проверьте файлы и доступность служб; содержимое скрыто."), flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
