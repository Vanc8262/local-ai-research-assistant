"""The scan for keys and passwords. What looks like a key is put together here at run time, so that no scanner
trips over this file."""
import random
import string
import time
from pathlib import Path

import pytest

from assistant.chat import secrets_scan
from assistant.chat.secrets_scan import holds_key, secret_values

ROOT = Path(__file__).resolve().parents[1]
MIXED = "a1B2c3D4e5" * 10          # letters and digits, as in a key
BEGIN = "-----BEGIN "

KEYS = {
    "private key": BEGIN + "PRIVATE KEY-----\nMIIE",
    "rsa": BEGIN + "RSA PRIVATE KEY-----",
    "openssh": BEGIN + "OPENSSH PRIVATE KEY-----",
    "pgp": BEGIN + "PGP PRIVATE KEY BLOCK-----",
    "aws": "AKIA" + "A" * 16,
    "aws session": "ASIA" + "B2" * 8,
    "github": "ghp_" + MIXED[:36],
    "github app": "ghs_" + MIXED[:36],
    "github fine-grained": "github_pat_" + MIXED[:22] + "_" + MIXED[:59],
    "google": "AIza" + MIXED[:35],
    "google, newer": "AQ." + MIXED[:50],
    "google sign-in": "GOCSPX-" + MIXED[:28],
    "openai": "sk-" + MIXED[:48],
    "openai project": "sk-proj-" + MIXED[:80],
    "anthropic": "sk-ant-api03-" + MIXED[:90],
    "slack": "xoxb-" + "123456789012-" + MIXED[:24],
    "slack app": "xapp-1-" + MIXED[:30],
    "stripe": "sk_live_" + MIXED[:24],
    "stripe restricted": "rk_test_" + MIXED[:24],
    "stripe webhook": "whsec_" + MIXED[:32],
    "hugging face": "hf_" + MIXED[:34],
    "tavily": "tvly-dev-" + MIXED[:32],
    "gitlab": "glpat-" + MIXED[:20],
    "npm": "npm_" + MIXED[:36],
    "google access": "ya29." + MIXED[:40],
    "jwt": "eyJ" + MIXED[:30] + ".eyJ" + MIXED[:40] + "." + MIXED[:43],
    "bearer": "Bearer " + MIXED[:20],
    "basic": "authorization: basic " + MIXED[:22] + "==",
    "address": "postgres://me:" + "p4ss@db.example/x",
    "address without a name": "redis://:" + "p4ss@db.example",
}

NEAR_MISSES = {
    "public key": BEGIN + "PUBLIC KEY-----\nMIIE",
    "aws, short": "AKIA" + "A" * 15,
    "aws, inside a word": "XAKIA" + "A" * 16,
    "github, short": "ghp_" + MIXED[:20],
    "github fine-grained, short": "github_pat_" + MIXED[:10],
    "google, short": "AIza" + MIXED[:30],
    "google, newer, short": "AQ." + MIXED[:10],
    "google sign-in, short": "GOCSPX-" + MIXED[:10],
    "openai, a word": "a task-" + MIXED[:30],
    "openai, a placeholder": "sk-" + "put-the-key-from-the-site-here",
    "slack, short": "xoxb-" + "12345",
    "stripe, short": "sk_live_" + MIXED[:8],
    "hugging face, a function": "hf_" + "hub_download_with_retries_and_more",
    "tavily, short": "tvly-" + MIXED[:6],
    "gitlab, short": "glpat-" + MIXED[:10],
    "npm, a variable": "npm_" + "config_registry_of_this_project_here",
    "google access, short": "ya29." + MIXED[:8],
    "jwt, a part": "eyJ" + MIXED[:30] + "." + MIXED[:40],
    "bearer, short": "Bearer " + MIXED[:19],
    "bearer, words": "Bearer " + "authentication-is-needed-here",
    "bearer, filled in": "Bearer {" + MIXED[:30] + "}",
    "bearer, a placeholder": "Bearer your-key-number-1-goes-here",
    "address, letters only": "postgres://me:" + "pass@db.example/x",
    "address, filled in": "postgres://me:{pass" + "1}@db.example", "address, angled": "postgres://me:<pass" + "1>@db",
    "address, a variable": "postgres://me:$PASS" + "1@db.example",
    "address, a port": "http://127.0.0.1:8080/v1/a@b2",
}


@pytest.mark.parametrize("text", KEYS.values(), ids=KEYS)
def test_known_forms_are_found(text):
    assert holds_key(text)
    assert holds_key(f"before {text} after")
    assert holds_key(f'{{"x": "{text}"}}')
    assert holds_key(f"line\\n{text}")          # a line break that is written out, as in JSON


@pytest.mark.parametrize("text", NEAR_MISSES.values(), ids=NEAR_MISSES)
def test_near_misses_are_left_alone(text):
    assert not holds_key(text)


WORD = "pass" + "word"
VALUE = "k3y" + "Zq81" * 4


@pytest.mark.parametrize("text", [
    f'{WORD} = "{VALUE}"', f"{WORD}='{VALUE}'", f"DB_{WORD.upper()}={VALUE}", f"export API_TOKEN={VALUE}\n",
    f"client_secret: {VALUE}", f'"api_key": "{VALUE}",', f'"apiKey":"{VALUE}"', f"api-key: '{VALUE}'",
    f'token: str = "{VALUE}"', f'token: str | None = "{VALUE}"', f'const accessToken: string = "{VALUE}";',
    f'os.environ["API_TOKEN"] = "{VALUE}"', f'token := "{VALUE}"', f'"secret" => "{VALUE}"',
    f'if token == "{VALUE}":', f'{{\\"{WORD}\\": \\"{VALUE}\\"}}', f'f(token="{VALUE}")', f"f(token={VALUE})",
    f"AWS_SECRET_ACCESS_KEY={VALUE}/+{VALUE}", f"private_key = {VALUE}", f"token: {VALUE}{VALUE}=",
    f'token = b"{VALUE}"', f"https://x.example/?token={VALUE}&id=xxxx", f'secrets = ["x"]\nsecret="{VALUE}"',
    f'{WORD} = "' + VALUE + "$" * 300 + '"',
    f"API key: {VALUE}", f"**{WORD.title()}:** {VALUE}", f"**API key**: {VALUE}", f"__API key:__ {VALUE}",
    f"`{WORD}`: `{VALUE}`", f"*Access key*: **{VALUE}**", f"- **Secret key** = {VALUE}", f"AccountKey={VALUE};x=1",
    f'encryption_key="{VALUE}"', f"passphrase={VALUE}", f"Pass phrase: {VALUE}",
    f"{WORD.upper()}=super_secret_pass_123\n", f"{WORD} = SuperSecretPass123",
])
def test_a_secret_name_set_to_a_literal_is_found(text):
    assert holds_key(text)


FENCE = "```"


@pytest.mark.parametrize("text", [
    f"**`API_KEY`**: {VALUE}", f"**`API_KEY`** = `{VALUE}`", f'**"api_key"**: "{VALUE}"', f"***`API key`***: {VALUE}",
    f"`**API key**`: {VALUE}", f'**\\"api_key\\"**: {VALUE}', f"**API key:** ``{VALUE}``", f'token = """{VALUE}"""',
    "postgres://u:Xk$9d" + "Lq2@h/db", "postgres://u:Xk9{d" + "L}q2@h/db", "postgres://u:X<k9>" + "Lq2@h/db",
    f"Bearer `{VALUE}ab1`", f"Bearer **{VALUE}ab1**", f"Bearer: {VALUE}ab1", f"**Bearer:** `{VALUE}ab1`",
    f"| API key | {VALUE} |", f"| `API_KEY` | `{VALUE}` |", f"| **Token**              | {VALUE} |", f"|token|{VALUE}|",
    f"API\u00a0key: {VALUE}", f"API  key: {VALUE}", f"API key:\u00a0{VALUE}", f"API key (prod): {VALUE}",
    f"**API key** (prod, 2nd): {VALUE}", f"**API key (prod)**: {VALUE}",
    f"API key:\n{VALUE}", f"API key:\r\n\r\n{VALUE}\r\nnext", f"**API key:**\n\n`{VALUE}`\n", f"API key:\n- {VALUE}\n",
    f"API key:\n{FENCE}\n{VALUE}\n{FENCE}", f"API key:\n\n{FENCE}text\n  {VALUE}\n{FENCE}", f"API key:\n{VALUE * 20}\n",
    f"{WORD.title()}:\ncorrect-horse-battery-9", f"{WORD.title()}: correct-horse-battery-9",
    "**API key: qRtk_" + "Zp47mNxWcVbHjLs**", "token: qRtk_" + "Zp47mNxWcVbHjLs|",
    "API key: qRtk_" + "Zp47mNxWcVbHjLs",
    f"signing_key = {VALUE}", f"MASTER_KEY={VALUE}", f"Signing key: {VALUE}",
    "API key: " + "550e8400-e29b-41d4-a716-446655440000",
    "API key: " + "ab3d-ef7h-jk2m-np9q-rs4t", "Basic QWxhZGRpbjpvcGVu" + "IHNlc2FtZQ==",
])
def test_keys_as_people_write_them(text):
    assert holds_key(text)


@pytest.mark.parametrize("text", [
    "API key: gemini-3.5-flash-lite-preview", "**API key**: gemini-3.5-flash-lite-preview.",
    "Basic src/components/widgets2/index.tsx", "Basic src/components/MyWidget2/index.tsx",
    "Account key: 2024-05-06T12:00:00Z", "token: 2024-05-06T12:00:00.123+02:00",
    "Get an API key: https://studio.example.com/app2/keys", "token | SomeType | None",
    "x = token | other_token_v2_here",
    "if not token:\n    other_token_v2_here\n", "if token:\n    load_model_v2(token)\n",
    "API_KEY=\n" + "DEVICE_NAME_2=somebody",
    "secret:\n  name_of_secret_v2: x", "API key:\nAsk for 1 at studio.example.com/keys/2",
    "| Token | Use number 1 of them |",
    "def get_token(user): Abcdefgh12345678x",
])
def test_what_only_stands_beside_such_a_name_is_left_alone(text):
    assert not holds_key(text)


@pytest.mark.parametrize("text", [
    "token = secrets.token_urlsafe(32)", 'api_key_env = "GEMINI_API_KEY"', "token = oauth2.get_token_for(user)",
    "token = self.auth2.access_token", "token = response_v2.json()['access_token']", "token = new_token_v2_of_store",
    "if token == other_token_v2_here:", "f(token=token_of_device_2, x=1)", "max_tokens: 4096",
    "tokens = 1234567890123456789",
    'tokenizer = "google/gemma-4-e4b-it-gguf"', 'token_url = "https://oauth2.example.com/v1/token"',
    "API_KEY_FILE=/home/me/keys/key1.txt", f'{WORD} = "short1"', f'{WORD} = "onlylettersinthisone"',
    f'{WORD} = "1234567890123456"', f'{WORD}: "Use at least 16 letters and digits"',
    f'{WORD} = "your-{WORD}-goes-here-123"', 'api_key = "your_api_key_number_1"', 'token = "xxxxxxxxxxxxxxxx1234"',
    'token = "<the token of device 1>"', 'token = "<token-of-device-1>"', "API_KEY=<key-number-1-from-the-site>",
    "API_KEY=${GEMINI_API_KEY_1}", 'token = "${DEVICE_TOKEN_NUMBER_1}"', 'token = f"{prefix_number_1}-{rest_of_it}"',
    'api_key = os.environ["GEMINI_API_KEY_1"]', "api_key = os.environ.get('GEMINI_KEY_1')",
    "api_key: os.environ/GEMINI_API_KEY_1", 'api_key = "os.environ/GEMINI_API_KEY_1"',
    "const token = process.env.API_TOKEN_1234;", 'token = "abc1...................."', "",
])
def test_ordinary_code_and_placeholders_are_left_alone(text):
    assert not holds_key(text)


@pytest.mark.parametrize("form", [
    "API key: V", "**API key: V**", "**API key:** V", "**`API_KEY`**: V", "`API_KEY`: `V`", "token: V|", "| API key | V |",
    "token = V", "f(token=V, x=1)", "API_KEY=V\n", 'token = "V"', "secret: V.", "API key (prod): V", "API key:\nV\n",
    f"API key:\n{FENCE}\nV\n{FENCE}", "AccountKey=V;x=1", "Bearer V", "Bearer **V**", "Basic V", "a://b:V@c",
])
def test_random_values_are_not_taken_for_code(form):
    made = random.Random(7)         # the same values each time
    letters = string.ascii_letters + string.digits + "_-"
    values = ["".join(made.choices(letters, k=made.randint(20, 40))) for _ in range(300)]
    assert [value for value in values if any(map(str.isdigit, value)) and not holds_key(form.replace("V", value))] == []


def test_settings_of_git_are_no_secrets():
    env = {"GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_KEY_12": "commit.gpgsign"}
    assert secret_values(env) == ()
    assert secret_values({"MY_GIT_CONFIG_KEY_1": "safe.directory", "GIT_CONFIG_KEY": "commit.gpgsign"}) != ()


def test_values_of_secret_variables_are_found():
    names = ("GEMINI_API_KEY", "my_token", "SECRET_THING", "DB_" + WORD.upper())
    for name in names:
        values = secret_values({name: " only letters here \n", "HOME": "/home/somebody"})
        assert values == ("only letters here",)
        assert holds_key("x only letters here x", values) and not holds_key("x only letters x", values)
    assert secret_values({"A_KEY": "elevenchars", "PATH": "/usr/bin:/usr/local/bin"}) == ()


def test_the_environment_of_the_app_is_always_looked_at(monkeypatch):
    monkeypatch.setattr(secrets_scan, "_OF_THIS_APP", ("plain words as a value",))
    assert holds_key("so: plain words as a value.") and holds_key("so: plain words as a value.", ("another value",))


def test_this_repo_holds_no_match():
    files = [ROOT / "README.md", *(ROOT / "assistant").rglob("*.py"), *(ROOT / "assistant").rglob("*.md")]
    assert len(files) > 40
    assert [str(f) for f in files if holds_key(f.read_text(encoding="utf-8"))] == []


@pytest.mark.parametrize("piece", [
    "a", " ", "-", "sk-", "sk-a", "AKIA", "AIza", "ghp_", "xoxb-", "token", "token=", "token = ", "token:a ", "token: ",
    "token" + " " * 19, "token=a_", "token=a1_", "token=a.b1", 'token="', 'token="a', 'token="{', 'token="<', "token-",
    "api_key_", BEGIN, BEGIN + "A ", "\\n", "%3D", 'token="a1{', "token=xxxx1", "secret=your-1", "pass" + "word_" * 7,
    "a://", "a://b:", "a://b:c1", "://:", "://:a1{@", "Bearer ", "Bearer a", "eyJ", "eyJ-", "eyJaaaaaaaaaaaaaaaa.",
    "token:\n", "token:\n\n\n", "token:\n```\n", "token:\n" + "a" * 90 + "\n", "token:\n" + "a1" * 90, "token (",
    "token (a): ",
    "token|", "| token | ", "token" + "*`" * 3, "token:**`", "api" + " " * 3, "Bearer `", "Bearer:", "Basic a/b1/",
    "x://a:$1",
    "api key: a-b1-", "token: " + "ab-1." * 25, "token" + "\u00a0" * 39,
    "**", "api key", "api key**", "api key: **", "token: ** ", "token: a = ",
    "token=" + "ab_1." * 30 + "(", 'token="' + "a1 " * 20, "é", "A1",
])
def test_long_text_is_quick(piece):
    text = piece * (1_000_000 // len(piece))

    def seconds():
        started = time.thread_time()
        holds_key(text)
        return time.thread_time() - started

    # The best of three, for a PC that is busy with something else. A pattern that runs away takes minutes.
    assert any(seconds() < 0.9 for _ in range(3))


@pytest.mark.parametrize("text", [f'{WORD} = "{VALUE}"', "sk-" + MIXED[:40], KEYS["jwt"], KEYS["address"]])
def test_a_key_is_found_wherever_the_pieces_of_a_long_text_end(text, monkeypatch):
    monkeypatch.setattr(secrets_scan, "STEP", 50)
    assert all(holds_key("." * before + " " + text + " " + "." * 120) for before in range(60))
    monkeypatch.undo()
    assert all(holds_key("." * (secrets_scan.STEP - back) + " " + text) for back in range(0, 80, 7))


def test_the_end_of_a_piece_does_not_make_a_key(monkeypatch):
    monkeypatch.setattr(secrets_scan, "STEP", 7)
    for text in ("a task-" + MIXED[:30], 'token: SomeKindOfToken2 = "x"', 'tokenizer = "google/gemma-4-e4b-it"'):
        assert not any(holds_key(" " * before + text) for before in range(8))
