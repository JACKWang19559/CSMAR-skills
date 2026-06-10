import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from csmarapi.CsmarService import CsmarService
    _CSMAR_IMPORT_ERROR = None
except ImportError as exc:
    CsmarService = None
    _CSMAR_IMPORT_ERROR = exc

_CSMAR_INSTANCE = None
_CSMAR_LOGGED_IN = False
_CSMAR_CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".csmar_config.json")
_CSMAR_WORK_DIR = os.path.join(os.path.expanduser("~"), "csmardata")


def _get_instance():
    global _CSMAR_INSTANCE
    if CsmarService is None:
        detail = f" Original import error: {_CSMAR_IMPORT_ERROR}" if _CSMAR_IMPORT_ERROR else ""
        raise RuntimeError(
            "Missing CSMAR official SDK package 'csmarapi' or one of its dependencies. "
            "Install dependencies and copy the official SDK into this skill directory "
            f"before calling CSMAR APIs.{detail}"
        )
    if _CSMAR_INSTANCE is None:
        _CSMAR_INSTANCE = CsmarService()
    return _CSMAR_INSTANCE


def _encode_pwd(pwd):
    return base64.b64encode(pwd.encode("utf-8")).decode("utf-8")


def _decode_pwd(encoded):
    try:
        return base64.b64decode(encoded.encode("utf-8")).decode("utf-8")
    except Exception:
        return encoded


def _save_config(account, pwd, lang="0", belong="0"):
    config = {"account": account, "pwd": _encode_pwd(pwd), "lang": lang, "belong": belong}
    with open(_CSMAR_CONFIG_PATH, "w") as f:
        json.dump(config, f)


def _load_config():
    if os.path.exists(_CSMAR_CONFIG_PATH):
        with open(_CSMAR_CONFIG_PATH, "r") as f:
            config = json.load(f)
        if "pwd" in config:
            config["pwd"] = _decode_pwd(config["pwd"])
        return config
    return None


def _has_saved_config():
    return os.path.exists(_CSMAR_CONFIG_PATH)


def _auto_login():
    global _CSMAR_LOGGED_IN
    if _CSMAR_LOGGED_IN:
        return True
    config = _load_config()
    if not config:
        return False
    try:
        csmar = _get_instance()
        csmar.login(config["account"], config["pwd"], config.get("lang", "0"), config.get("belong", "0"))
        token_path = os.path.join(os.getcwd(), "token.txt")
        if os.path.exists(token_path):
            _CSMAR_LOGGED_IN = True
            return True
        return False
    except Exception:
        _CSMAR_LOGGED_IN = False
        return False


def _ensure_login():
    if _auto_login():
        return None
    return {
        "need_credentials": True,
        "message": "首次使用CSMAR需要提供个人注册账号信息。请在后续对话中提供您的CSMAR账号（用户名/手机号/邮箱）和密码，我将为您保存以便后续自动登录。您也可以直接调用 csmar_login 函数传入 account 和 pwd 参数。"
    }


def csmar_login(account=None, pwd=None, lang="0", belong="0"):
    global _CSMAR_LOGGED_IN
    if account is None or pwd is None:
        config = _load_config()
        if config:
            account = account or config.get("account")
            pwd = pwd or config.get("pwd")
            lang = lang or config.get("lang", "0")
            belong = belong or config.get("belong", "0")
        else:
            return {
                "need_credentials": True,
                "message": "首次使用CSMAR需要提供个人注册账号信息。请提供您的CSMAR账号（用户名/手机号/邮箱）和密码，我将为您保存以便后续自动登录。"
            }
    lang = str(lang)
    belong = str(belong)
    if lang not in ("0", "1", "2"):
        lang = "0"
    if belong not in ("0", "1"):
        belong = "0"
    csmar = _get_instance()
    csmar.login(account, pwd, lang, belong)
    token_path = os.path.join(os.getcwd(), "token.txt")
    if os.path.exists(token_path):
        _save_config(account, pwd, lang, belong)
        _CSMAR_LOGGED_IN = True
        return {"code": 0, "msg": "login success", "account": account}
    return {"code": -1, "msg": "login failed, please check your account and password"}


def csmar_check_auth():
    if _has_saved_config():
        config = _load_config()
        return {
            "has_credentials": True,
            "saved_account": config.get("account", ""),
            "logged_in": _CSMAR_LOGGED_IN,
            "message": f"已保存CSMAR账号: {config.get('account', '')}，登录状态: {'已登录' if _CSMAR_LOGGED_IN else '未登录'}"
        }
    return {
        "has_credentials": False,
        "logged_in": False,
        "message": "尚未配置CSMAR账号，首次使用时请提供账号和密码。"
    }


def csmar_reset_auth():
    global _CSMAR_INSTANCE, _CSMAR_LOGGED_IN
    _CSMAR_LOGGED_IN = False
    _CSMAR_INSTANCE = None
    if os.path.exists(_CSMAR_CONFIG_PATH):
        os.remove(_CSMAR_CONFIG_PATH)
    token_path = os.path.join(os.getcwd(), "token.txt")
    if os.path.exists(token_path):
        os.remove(token_path)
    signcode_path = os.path.join(os.getcwd(), "signCode.txt")
    if os.path.exists(signcode_path):
        os.remove(signcode_path)
    return {"message": "已清除保存的CSMAR账号信息，下次使用时需要重新提供账号密码。"}


def csmar_get_dbs():
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    return csmar.getListDbs()


def csmar_get_tables(database_name):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    return csmar.getListTables(database_name)


def csmar_get_fields(table_name):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    return csmar.getListFields(table_name)


def csmar_preview(table_name):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    return csmar.preview(table_name)


def csmar_query_count(columns, condition, table_name, start_time=None, end_time=None):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    args = [columns, condition, table_name]
    if start_time:
        args.append(start_time)
    if end_time:
        args.append(end_time)
    return csmar.queryCount(*args)


def csmar_query(columns, condition, table_name, start_time=None, end_time=None):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    args = [columns, condition, table_name]
    if start_time:
        args.append(start_time)
    if end_time:
        args.append(end_time)
    result = csmar.query(*args)
    if isinstance(result, list):
        return json.dumps(result, ensure_ascii=False, indent=2)
    if isinstance(result, dict):
        return json.dumps(result, ensure_ascii=False, indent=2)
    return str(result)


def csmar_query_df(columns, condition, table_name, start_time=None, end_time=None):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    args = [columns, condition, table_name]
    if start_time:
        args.append(start_time)
    if end_time:
        args.append(end_time)
    df = csmar.query_df(*args)
    if df is not None and hasattr(df, "to_string"):
        return df.to_string()
    return str(df)


def csmar_download(columns, condition, table_name, start_time=None, end_time=None):
    auth_check = _ensure_login()
    if auth_check:
        return auth_check
    csmar = _get_instance()
    args = [columns, condition, table_name]
    if start_time:
        args.append(start_time)
    if end_time:
        args.append(end_time)
    csmar.getPackResultExt(*args)
    signcode_path = os.path.join(os.getcwd(), "signCode.txt")
    sign_code = None
    if os.path.exists(signcode_path):
        with open(signcode_path, "r") as f:
            sign_code = f.read().strip()
    zip_dir = os.path.join(_CSMAR_WORK_DIR, "zip")
    zip_path = os.path.join(zip_dir, f"{sign_code}.zip") if sign_code else None
    result = {"signCode": sign_code}
    if zip_path and os.path.exists(zip_path):
        result["zipPath"] = zip_path
    return result


def csmar_unzip(file_path):
    csmar = _get_instance()
    csmar.unzipSingle(file_path)
    (pre_file_name, _) = os.path.splitext(os.path.basename(file_path))
    extract_dir = os.path.join(_CSMAR_WORK_DIR, pre_file_name)
    files = []
    if os.path.exists(extract_dir):
        files = os.listdir(extract_dir)
    return {"extractDir": extract_dir, "files": files}


def csmar_load_data(file_path, count=10000):
    csmar = _get_instance()
    csmar.dataList = []
    result = csmar.loadData(file_path, count)
    if result:
        return json.dumps(result, ensure_ascii=False, indent=2)
    return "No data loaded"


def csmar_logout():
    global _CSMAR_INSTANCE, _CSMAR_LOGGED_IN
    _CSMAR_LOGGED_IN = False
    _CSMAR_INSTANCE = None
    token_path = os.path.join(os.getcwd(), "token.txt")
    if os.path.exists(token_path):
        os.remove(token_path)
    signcode_path = os.path.join(os.getcwd(), "signCode.txt")
    if os.path.exists(signcode_path):
        os.remove(signcode_path)
    return {"code": 0, "msg": "logout success"}


SKILL_MANIFEST = {
    "name": "csmar",
    "description": "CSMAR(国泰安)经济金融研究数据库Python数据接口。基于urllib3+websocket的官方SDK，支持登录认证、查询数据库/表/字段、预览数据、条件查询、打包下载等功能。首次使用会自动提示输入账号密码并长期保存。",
    "version": "1.2.0",
    "functions": {
        "csmar_login": {
            "description": "登录CSMAR数据库(仅限个人注册账号)。首次使用需提供account和pwd，登录成功后凭证将长期保存，后续自动登录。",
            "parameters": {
                "account": {"type": "string", "description": "用户名/已验证电话/已验证邮箱", "required": False},
                "pwd": {"type": "string", "description": "密码", "required": False},
                "lang": {"type": "string", "description": "语言(0中文/1英文/2繁体,默认0)", "required": False, "default": "0"},
                "belong": {"type": "string", "description": "归属(0国内/1国外,默认0)", "required": False, "default": "0"},
            },
        },
        "csmar_check_auth": {
            "description": "检查CSMAR账号配置状态(是否已保存凭证、是否已登录)",
            "parameters": {},
        },
        "csmar_reset_auth": {
            "description": "清除已保存的CSMAR账号凭证",
            "parameters": {},
        },
        "csmar_get_dbs": {
            "description": "查看已购买的数据库名称列表",
            "parameters": {},
        },
        "csmar_get_tables": {
            "description": "查看指定数据库下的数据表名称列表",
            "parameters": {
                "database_name": {"type": "string", "description": "数据库名称(可通过csmar_get_dbs获得)", "required": True},
            },
        },
        "csmar_get_fields": {
            "description": "查看指定数据表中所有字段信息",
            "parameters": {
                "table_name": {"type": "string", "description": "表名称(可通过csmar_get_tables获得)", "required": True},
            },
        },
        "csmar_preview": {
            "description": "预览指定数据表的数据",
            "parameters": {
                "table_name": {"type": "string", "description": "表名称", "required": True},
            },
        },
        "csmar_query_count": {
            "description": "查询指定条件下的数据记录条数",
            "parameters": {
                "columns": {"type": "array", "description": "字段列表,如['Stkcd','ShortName','Accper']", "required": True},
                "condition": {"type": "string", "description": "SQL条件语句,如\"Stkcd='000001'\",不支持order by", "required": True},
                "table_name": {"type": "string", "description": "表名称", "required": True},
                "start_time": {"type": "string", "description": "开始时间(YYYY-MM-DD,非必填)", "required": False},
                "end_time": {"type": "string", "description": "结束时间(YYYY-MM-DD,非必填)", "required": False},
            },
        },
        "csmar_query": {
            "description": "查询数据表数据(返回JSON格式,一次最多20万条)",
            "parameters": {
                "columns": {"type": "array", "description": "字段列表,如['Stkcd','ShortName','Accper']", "required": True},
                "condition": {"type": "string", "description": "SQL条件语句,如\"Stkcd='000001'\",不支持order by", "required": True},
                "table_name": {"type": "string", "description": "表名称", "required": True},
                "start_time": {"type": "string", "description": "开始时间(YYYY-MM-DD,非必填)", "required": False},
                "end_time": {"type": "string", "description": "结束时间(YYYY-MM-DD,非必填)", "required": False},
            },
        },
        "csmar_query_df": {
            "description": "查询数据表数据(返回DataFrame表格格式,一次最多20万条)",
            "parameters": {
                "columns": {"type": "array", "description": "字段列表,如['Stkcd','ShortName','Accper']", "required": True},
                "condition": {"type": "string", "description": "SQL条件语句,如\"Stkcd='000001'\",不支持order by", "required": True},
                "table_name": {"type": "string", "description": "表名称", "required": True},
                "start_time": {"type": "string", "description": "开始时间(YYYY-MM-DD,非必填)", "required": False},
                "end_time": {"type": "string", "description": "结束时间(YYYY-MM-DD,非必填)", "required": False},
            },
        },
        "csmar_download": {
            "description": "打包下载数据并获取结果(适合大数据量下载,通过WebSocket监听进度)",
            "parameters": {
                "columns": {"type": "array", "description": "字段列表", "required": True},
                "condition": {"type": "string", "description": "SQL条件语句", "required": True},
                "table_name": {"type": "string", "description": "表名称", "required": True},
                "start_time": {"type": "string", "description": "开始时间(YYYY-MM-DD,非必填)", "required": False},
                "end_time": {"type": "string", "description": "结束时间(YYYY-MM-DD,非必填)", "required": False},
            },
        },
        "csmar_unzip": {
            "description": "解压下载的数据包",
            "parameters": {
                "file_path": {"type": "string", "description": "压缩包绝对路径", "required": True},
            },
        },
        "csmar_load_data": {
            "description": "加载已下载解压后的CSV文件数据",
            "parameters": {
                "file_path": {"type": "string", "description": "文件绝对路径", "required": True},
                "count": {"type": "integer", "description": "加载记录条数(默认10000)", "required": False},
            },
        },
        "csmar_logout": {
            "description": "退出登录(不会清除保存的凭证,下次使用仍会自动登录)",
            "parameters": {},
        },
    },
}


def dispatch(function_name, arguments):
    fn_map = {
        "csmar_login": csmar_login,
        "csmar_check_auth": csmar_check_auth,
        "csmar_reset_auth": csmar_reset_auth,
        "csmar_get_dbs": csmar_get_dbs,
        "csmar_get_tables": csmar_get_tables,
        "csmar_get_fields": csmar_get_fields,
        "csmar_preview": csmar_preview,
        "csmar_query_count": csmar_query_count,
        "csmar_query": csmar_query,
        "csmar_query_df": csmar_query_df,
        "csmar_download": csmar_download,
        "csmar_unzip": csmar_unzip,
        "csmar_load_data": csmar_load_data,
        "csmar_logout": csmar_logout,
    }
    fn = fn_map.get(function_name)
    if fn is None:
        return json.dumps({"error": f"Unknown function: {function_name}"}, ensure_ascii=False)
    try:
        if isinstance(arguments, str):
            arguments = json.loads(arguments)
        result = fn(**arguments)
        if isinstance(result, (dict, list)):
            return json.dumps(result, ensure_ascii=False, indent=2)
        return str(result)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(json.dumps(SKILL_MANIFEST, ensure_ascii=False, indent=2))
        sys.exit(0)
    func_name = sys.argv[1]
    func_args = sys.argv[2]
    output = dispatch(func_name, func_args)
    print(output)
