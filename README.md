# CSMAR Skill

CSMAR Skill is a Codex/agent skill wrapper for the CSMAR (GTA, Guotaian) financial and economic research database. It provides command-line callable functions for authentication, database/table/field discovery, preview queries, conditional queries, package downloads, unzip, and local CSV loading.

This repository contains the skill wrapper, documentation, and the public CSMAR Python SDK package (`csmarapi`) needed by the wrapper.

## What Is Included

- `SKILL.md`: skill instructions and usage examples.
- `csmar_skill.py`: dispatchable Python entrypoint used by the skill.
- `csmarapi/`: public CSMAR Python SDK files used by the wrapper.
- `requirements.txt`: Python runtime dependencies used by the wrapper and official SDK.

## What Is Not Included

- CSMAR account credentials, tokens, sign codes, logs, or downloaded datasets.

## Installation

1. Clone this repository.
2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Confirm the bundled SDK package exists next to `csmar_skill.py`:

```text
CSMAR-skills/
  SKILL.md
  csmar_skill.py
  csmarapi/
    __init__.py
    CsmarService.py
    UrlUtil.py
    ReportUtil.py
    config.ini
```

4. Confirm the wrapper can print its manifest:

```bash
python csmar_skill.py
```

## Usage

Login with a personal CSMAR account:

```bash
python csmar_skill.py csmar_login '{"account":"your_account","pwd":"your_password"}'
```

List available databases:

```bash
python csmar_skill.py csmar_get_dbs '{}'
```

Query data:

```bash
python csmar_skill.py csmar_query '{"columns":["Stkcd","ShortName","Accper"],"condition":"Stkcd=\"000001\"","table_name":"FS_Combas"}'
```

## Credential And Data Safety

- The wrapper stores credentials in `~/.csmar_config.json` after login for automatic reuse.
- The saved password is Base64-encoded for transport convenience only. Base64 is not encryption.
- Use `csmar_reset_auth` to remove saved local credentials and runtime token files.
- Runtime files such as `token.txt`, `signCode.txt`, logs, and downloaded datasets are ignored by Git.
- Do not commit CSMAR credentials, tokens, downloaded commercial datasets, or institution-only data.

## License

The wrapper code and documentation in this repository are licensed under the MIT License. The bundled public CSMAR SDK files retain their original upstream notices and authorship headers. This repository does not grant rights to the CSMAR service, CSMAR documentation, or any data retrieved from CSMAR.

Use this project only with an account and data permissions authorized by CSMAR/GTA.
