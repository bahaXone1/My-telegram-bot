# bahaX_BOT_FINAL.py
# Финальная версия: токен на месте, API-менеджер с цветами, фикс ответа.

from typing import Dict, Any, Optional, List, Tuple
import asyncio, time, json, os, aiohttp, logging, re, html, ipaddress, secrets, random, string
from urllib.parse import urlsplit
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Dice, LabeledPrice
from telegram.ext import (
    ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler,
    MessageHandler, filters, ChatMemberHandler, PreCheckoutQueryHandler
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ═══════════════════════════════════════════════════════════════
# 1. НАСТРОЙКИ БОТА
# ═══════════════════════════════════════════════════════════════
BOT_TOKEN = "9205656560:AAEm9jHbSNh1uuGNOGrUluLj5ggSvuXAAzQ"
GROUP_ID = -1003038685431
ADMIN_ID = 6268004414

# ═══════════════════════════════════════════════════════════════
# 2. ТВОИ 3 API
# ═══════════════════════════════════════════════════════════════
DEFAULT_APIS = [
    {
        "name": "NexxLike",
        "url": "https://sublike.thug4ff.xyz/like?uid={uid}&region=AG&key=bagirov789&credits=maxim",
        "type": "sub"
    },
    {
        "name": "Sublike",
        "url": "https://sublike.thug4ff.xyz/like?uid={uid}&region=ag&key=bagirov22&credits=viro",
        "type": "sub"
    },
    {
        "name": "Zerolike",
        "url": "https://zerolike.freeifrebot.online/like?key=ZEROLIKES-C2OBZ3&server_name=id&uid={uid}",
        "type": "zero"
    },
]

# ────────────────────────────── ДАЛЬШЕ НЕ ТРОГАЙ ──────────────────────────────
OWNER_ID = ADMIN_ID
ADMIN_IDS: set = {OWNER_ID}
ADMINSF = "admins.json"

OFFICIAL_CHAT = "https://t.me/rccola_like"
BUY_LINK = "https://t.me/bahavdele"
SHOP_LINK = "https://t.me/addlikebaha_bot"
BOT_USERNAME = "BahaX_bot"

E_HIRO = "5846075669590580949"; E_NICK = "5314413943035278948"; E_UID = "5258421738592553935"
E_LIM = "5393302369024882368"; E_TRY = "5258466217273871977"; E_CMD = "5231409950533644591"
E_ADM = "5370736473412757000"; E_PREM = "5458498696972880114"; E_REF = "6105016735310547954"
E_USR = "5458457963503049376"; E_TKT = "5330237710655306682"; E_TIME = "5852614259082530343"
E_BEF = "5222400230133081714"; E_ADD = "5454365405130810498"; E_AFT = "5454249887690415056"
E_ST = "5213195088720580639"; E_PRM = "5458498696972880114"; E_KEY = "5454386656628991407"
E_PHONE = "5453965363286925977"; E_ERR = "5370688996844249600"; E_BC = "5913236481220022288"
E_HI = "5433898524460722134"; E_HIST = "5258396243666681152"; E_LOG = "5289940334619406906"
E_PHOTO = "5231409950533644591"; E_STAR = "5258039825805624495"; E_MONEY = "5864095106096698177"

def tg(e, f): return f'<tg-emoji emoji-id="{e}">{f}</tg-emoji>'

FREE_API = os.getenv("FREE_API", "")
THUG_FREE_API = "https://sublike.thug4ff.xyz/like"
LIKE_API = os.getenv("LIKE_API", "")
CLEAR_API = os.getenv("CLEAR_API", "")

UF="users.json"; LF="user_limits.json"; RF="referrals.json"; AF="api_status.json"
APIF="api_pool.json"; GF="allowed_groups.json"; GUF="group_users.json"; GLF="group_user_limits.json"
HF="user_history.json"; BF="banned_users.json"; ACHF="ad_channels.json"; TF="tickets.json"
TCF="ticket_counter.json"; PRF="promocodes.json"; KEYSF="keys.json"; LOGSF="logs.json"
PHONESF="phones.json"; PAF="promo_activations.json"; CMF="chat_messages.json"; AF2="admin_settings.json"
DGF="dice_game.json"; GCF="gift_claimed.json"; ALF="autolike.json"; PBF="paid_balance.json"
PHOTOF="menu_photo.json"; GIFTPF="gift_balance.json"; GBF="group_balances.json"; GBMF="group_buyers.json"
GNAMEF="group_names.json"; GHISTF="group_history.json"; APIREQF = "api_requests.json"

REF_CLK=7; REF_CLK_REWARD=1; REF_REG=5; REF_REG_REWARD=2; REF_THR=15
DICE_COOLDOWN=24*3600; DICE_REWARD=1; BC_DELAY=0.1; GROUP_NAME_MAX=50
MAX_AUTOLIKE = 30; API_ROTATION_DEFAULT = 30; API_TIMEOUT = 90

MONTHS_RU=["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]

def fmt_date(ts):
    d = datetime.fromtimestamp(ts); return f"{d.day} {MONTHS_RU[d.month-1]} {d.year}"

def fmt_time_left(sec):
    sec=int(max(0,sec)); h=sec//3600; m=(sec%3600)//60
    if h>0: return f"{h} ч {m} мин"
    if m>0: return f"{m} мин"
    return f"{sec} сек"

allowed_users:set=set(); user_limits:dict={}
allowed_groups:dict={}; group_users:dict={}; group_user_limits:dict={}
user_history:dict={}; banned_users:set=set(); ad_channels:list=[]
pending_thug:dict={}; tickets:dict={}; ticket_counter:int=0
promocodes:dict={}; keys:dict={} 
logs:list=[]; phones:dict={}; promo_activations:dict={}; chat_messages:dict={}
admin_settings:Dict[str,Any]={"notify_chats":True,"hiro_price":2,"group_price":2,"thug_free_enabled":False,"thug_channels":[], "test_uid":"14556644333"}
dice_game:dict={}; gift_claimed:set=set()
autolike:Dict[str,Any]={"db":{},"report_group":0,"running":False,"stats":{"success":0,"limit":0,"error":0,"total_runs":0}}
admin_state:dict={}; user_states:dict={}; api_status:dict={"likes_frozen":False}
bc_temp:dict={}; menu_messages:dict={}
api_pool:Dict[str,Any]={"apis":[],"current":0,"threshold":API_ROTATION_DEFAULT,"total":0,"history":[]}
api_requests:Dict[str,int]={}
api_pool_lock = asyncio.Lock()
balance_lock = asyncio.Lock()
autolike_lock = asyncio.Lock()
admin_ticket_reply:dict={}; admin_chat_reply:dict={}
group_balances:dict={}; group_buyers:dict={}; group_names:dict={}; group_history:dict={}

def lj(fp, d):
    try:
        if os.path.exists(fp):
            with open(fp,"r",encoding="utf-8") as f: return json.load(f)
    except Exception as e:
        logging.warning("JSON load fail %s: %s", fp, e)
    return d

def sj(fp, d):
    try:
        tmp = fp + ".tmp"
        with open(tmp,"w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=2)
        os.replace(tmp, fp)
    except Exception as e:
        logging.error("JSON save fail %s: %s", fp, e)

def load_admins():
    global ADMIN_IDS
    env_ids = [int(x) for x in os.getenv("ADMIN_IDS","").split(",") if x.strip().isdigit()]
    file_ids = set(lj(ADMINSF, []))
    ADMIN_IDS = {OWNER_ID, *env_ids, *file_ids}

def save_admins():
    sj(ADMINSF, sorted([a for a in ADMIN_IDS if a != OWNER_ID]))

def is_admin(uid) -> bool:
    try: return int(uid) in ADMIN_IDS
    except: return False

def is_owner(uid) -> bool:
    try: return int(uid) == OWNER_ID
    except: return False

def add_admin(uid:int)->Tuple[bool,str]:
    if uid in ADMIN_IDS: return False,"Уже администратор"
    ADMIN_IDS.add(uid); save_admins(); add_log(f"add_admin: {uid}"); return True,"OK"

def remove_admin(uid:int)->Tuple[bool,str]:
    if uid == OWNER_ID: return False,"Главного владельца удалить нельзя"
    if uid not in ADMIN_IDS: return False,"Не админ"
    if len(ADMIN_IDS) <= 1: return False,"Нельзя удалить последнего админа"
    ADMIN_IDS.discard(uid); save_admins(); add_log(f"remove_admin: {uid}"); return True,"OK"

def add_log(txt):
    logs.insert(0,{"t":txt,"ts":time.time(),"date":datetime.now().strftime("%d.%m.%Y %H:%M:%S")})
    if len(logs)>1000: logs[:]=logs[:1000]
    sj(LOGSF, logs)

def add_hist(uid, cmd, tuid, res):
    u=str(uid)
    if u not in user_history: user_history[u]=[]
    user_history[u].insert(0,{"cmd":cmd,"uid":tuid,"res":res,"ts":time.time(),"date":datetime.now().strftime("%d.%m.%Y %H:%M:%S")})
    if len(user_history[u])>30: user_history[u]=user_history[u][:30]
    sj(HF, user_history)

def get_hist(uid):
    u=str(uid)
    if u not in user_history or not user_history[u]:
        return "📜 <b>История накруток</b>\n\n<blockquote>У вас пока нет ни одной накрутки.</blockquote>"
    txt="📜 <b>История накруток</b>\n\n<blockquote>"
    for e in user_history[u][:20]:
        txt+=f"🕐 {e['date']}\n   {e['cmd']} <code>{e['uid']}</code> — <b>{e['res']}</b>\n"
    return txt+"</blockquote>"

def add_chat_msg(uid, sender, text):
    u=str(uid)
    if u not in chat_messages: chat_messages[u]={"messages":[],"unread":0}
    if isinstance(chat_messages[u], list): chat_messages[u]={"messages":chat_messages[u],"unread":0}
    chat_messages[u]["messages"].insert(0,{"from":sender,"text":text,"ts":time.time(),"date":datetime.now().strftime("%d.%m %H:%M")})
    if len(chat_messages[u]["messages"])>50: chat_messages[u]["messages"]=chat_messages[u]["messages"][:50]
    if sender=="user": chat_messages[u]["unread"]=chat_messages[u].get("unread",0)+1
    sj(CMF, chat_messages)

def mark_chat_read(uid):
    u=str(uid)
    if u in chat_messages and isinstance(chat_messages[u], dict):
        chat_messages[u]["unread"]=0; sj(CMF, chat_messages)

def get_unread(uid):
    u=str(uid)
    if u not in chat_messages or not isinstance(chat_messages[u], dict): return 0
    return chat_messages[u].get("unread",0)

def get_chat_list():
    return [u for u,d in chat_messages.items()
            if (isinstance(d, dict) and d.get("messages")) or (isinstance(d, list) and d)]

def get_paid_balance(uid): return lj(PBF,{}).get(str(uid),0)
def add_paid_balance(uid, amount):
    b=lj(PBF,{}); b[str(uid)]=b.get(str(uid),0)+amount; sj(PBF,b)
def use_paid_balance(uid):
    b=lj(PBF,{}); u=str(uid)
    if b.get(u,0)<=0: return False
    b[u]-=1
    if b[u]<=0: del b[u]
    sj(PBF,b); return True

def get_gift_balance(uid): return lj(GIFTPF,{}).get(str(uid),0)
def add_gift_balance(uid, amount=1):
    g=lj(GIFTPF,{}); g[str(uid)]=g.get(str(uid),0)+amount; sj(GIFTPF,g)
def use_gift_balance(uid):
    g=lj(GIFTPF,{}); u=str(uid)
    if g.get(u,0)<=0: return False
    g[u]-=1
    if g[u]<=0: del g[u]
    sj(GIFTPF,g); return True

def get_dice_data(uid):
    u=str(uid)
    if u not in dice_game:
        dice_game[u]={"last_roll":0,"balance":0,"expire":0,"total_rolls":0,"total_wins":0}
        sj(DGF, dice_game)
    d=dice_game[u]
    if d.get("balance",0)>0 and d.get("expire",0)>0 and time.time()>d["expire"]:
        d["balance"]=0; d["expire"]=0; sj(DGF, dice_game)
    return d
def dice_can_roll(uid): return time.time()-get_dice_data(uid).get("last_roll",0)>=DICE_COOLDOWN
def dice_time_left(uid): return max(0,DICE_COOLDOWN-(time.time()-get_dice_data(uid).get("last_roll",0)))
def dice_balance(uid): return get_dice_data(uid).get("balance",0)
def dice_add_balance(uid, amount=1):
    u=str(uid); d=get_dice_data(u)
    d["balance"]=d.get("balance",0)+amount; d["expire"]=time.time()+DICE_COOLDOWN
    d["total_wins"]=d.get("total_wins",0)+1; sj(DGF, dice_game)
def dice_use_balance(uid):
    u=str(uid); d=get_dice_data(u)
    if d.get("balance",0)<=0: return False
    d["balance"]-=1
    if d["balance"]<=0: d["expire"]=0
    sj(DGF, dice_game); return True

def gift_available(uid): return str(uid) not in gift_claimed
def gift_claim(uid): gift_claimed.add(str(uid)); sj(GCF, list(gift_claimed))

def _normalize_keys():
    changed=False
    for uid, val in list(keys.items()):
        if isinstance(val, dict) and "keys" in val: continue
        if isinstance(val, dict) and "name" in val:
            keys[uid] = {"keys":[{ "id": "legacy_"+uid, "name": val.get("name","LEGACY"),
                "left": int(val.get("left",0)), "used": int(val.get("used",0)),
                "expire": float(val.get("expire",0)), "activated": float(val.get("activated",time.time())),
                "blocked": False }]}
            changed=True
    if changed: sj(KEYSF, keys)

def _active_key_entries(uid) -> List[dict]:
    u=str(uid)
    if u not in keys: return []
    now=time.time()
    return [k for k in keys[u].get("keys",[]) if not k.get("blocked") and k.get("left",0)>0 and (k.get("expire",0)==0 or k.get("expire",0)>now)]

def get_key_total_left(uid) -> int:
    return sum(int(k.get("left",0)) for k in _active_key_entries(uid))

def get_key_expire_min(uid) -> float:
    exps=[k.get("expire",0) for k in _active_key_entries(uid) if k.get("expire",0)>0]
    return min(exps) if exps else 0

def add_key_to_user(uid, name, left, duration_hours) -> bool:
    u=str(uid); now=time.time()
    if u not in keys: keys[u]={"keys":[]}
    keys[u]["keys"].append({
        "id": secrets.token_hex(6), "name": name, "left": int(left), "used": 0,
        "expire": (now + duration_hours*3600) if duration_hours>0 else 0,
        "activated": now, "blocked": False
    })
    sj(KEYSF, keys); return True

async def consume_activation(uid) -> bool:
    async with balance_lock:
        u=str(uid); now=time.time()
        if u in keys:
            cand=[k for k in keys[u].get("keys",[]) if not k.get("blocked") and k.get("left",0)>0 and (k.get("expire",0)==0 or k.get("expire",0)>now)]
            cand.sort(key=lambda x:x.get("activated",0))
            if cand:
                cand[0]["left"]-=1; cand[0]["used"]=cand[0].get("used",0)+1
                if cand[0]["left"]<=0:
                    keys[u]["keys"].remove(cand[0])
                    if not keys[u]["keys"]: del keys[u]
                sj(KEYSF, keys); return True
        if u in promo_activations:
            p=promo_activations[u]
            if p.get("left",0)>0 and (p.get("expire",0)==0 or p.get("expire",0)>now):
                p["left"]-=1; p["used"]=p.get("used",0)+1
                if p["left"]<=0: del promo_activations[u]
                sj(PAF, promo_activations); return True
        if use_paid_balance(uid): return True
        if use_gift_balance(uid): return True
        if dice_use_balance(uid): return True
        return False

def get_total_access(uid) -> int:
    return (get_key_total_left(uid) + get_paid_balance(uid) + get_gift_balance(uid)
            + dice_balance(uid) + (promo_activations.get(str(uid),{}).get("left",0) if str(uid) in promo_activations else 0))

def has_key(uid): return get_key_total_left(uid)>0
def has_promo(uid):
    u=str(uid)
    if u not in promo_activations: return False
    p=promo_activations[u]; now=time.time()
    return p.get("left",0)>0 and (p.get("expire",0)==0 or p.get("expire",0)>now)
def user_has_any_promo(uid): return str(uid) in promo_activations

def load_api_pool():
    global api_pool, api_requests
    data = lj(APIF, {})
    if isinstance(data, dict): api_pool.update(data)
    
    code_names = {a["name"] for a in DEFAULT_APIS}
    api_pool["apis"] = [a for a in api_pool.get("apis", []) if a.get("name") in code_names or a.get("manual")]
    
    existing_names = {a["name"] for a in api_pool["apis"]}
    import copy
    for api in DEFAULT_APIS:
        if api["name"] not in existing_names:
            new_api = copy.deepcopy(api)
            new_api["enabled"] = True
            new_api["requests"] = 0
            new_api["sent"] = 0
            new_api["success"] = 0
            new_api["zero"] = 0
            new_api["errors"] = 0
            new_api["manual"] = False
            api_pool["apis"].append(new_api)
            logging.info("Добавлен API из кода: %s", api["name"])
    
    api_pool.setdefault("current",0)
    api_pool.setdefault("threshold", API_ROTATION_DEFAULT)
    api_pool.setdefault("total",0); api_pool.setdefault("history",[])
    api_pool["current"]=max(0,min(int(api_pool["current"] or 0),max(0,len(api_pool["apis"])-1)))
    api_requests = lj(APIREQF, {})
    save_api_pool()

def save_api_pool():
    sj(APIF, api_pool); sj(APIREQF, api_requests)

def _enabled_apis() -> List[dict]:
    return [a for a in api_pool.get("apis",[]) if a.get("enabled",True)]

def validate_api_template(url) -> Tuple[bool,str]:
    if not isinstance(url,str) or len(url)>1800 or "{uid}" not in url:
        return False,"URL должен содержать {uid} и быть короче 1800 символов."
    try:
        parsed=urlsplit(url.replace("{uid}","123456789"))
        if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password:
            return False,"Разрешены только HTTPS URL без логина/пароля."
        host=parsed.hostname.lower().rstrip(".")
        if host in {"localhost","metadata.google.internal"} or host.endswith((".localhost",".local",".internal")):
            return False,"Локальные и внутренние адреса запрещены."
        try:
            ip=ipaddress.ip_address(host)
            if ip.is_private or ip.is_loopback or ip.is_link_local:
                return False,"Частные/локальные IP запрещены."
        except ValueError: pass
    except Exception:
        return False,"Некорректный URL."
    return True,"OK"

def parse_sub(data):
    if not isinstance(data, dict): return None
    added = None
    likes = data.get("likes")
    if isinstance(likes, dict): added = likes.get("added_by_api")
    if added is None:
        before = None; after = None
        if isinstance(likes, dict):
            before = likes.get("before"); after = likes.get("after")
        if before is not None and after is not None:
            try: added = int(after) - int(before)
            except: pass
    try: added = int(added) if added is not None else 0
    except: added = 0
    player = data.get("player") or {}
    nickname = player.get("nickname", "Игрок") if isinstance(player, dict) else "Игрок"
    status = data.get("status", 2)
    is_success = added > 0 or status in (1, 2)
    return {
        "success": bool(is_success),
        "status": status,
        "nickname": nickname,
        "likes_before": int((likes.get("before") if isinstance(likes,dict) else 0) or 0),
        "likes_after": int((likes.get("after") if isinstance(likes,dict) else 0) or 0),
        "added_by_api": added,
        "is_api_error": False,
        "error_message": "Достигнут дневной лимит игрока" if (is_success and added == 0) else ""
    }

def parse_zero(data):
    if not isinstance(data, dict): return None
    added = data.get("LikesGivenByAPI", data.get("added", 0))
    try: added = int(added)
    except: added = 0
    nickname = data.get("PlayerNickname", data.get("nickname", "Игрок"))
    status = data.get("status", 2)
    is_success = added > 0 or status in (1, 2)
    return {
        "success": bool(is_success),
        "status": status,
        "nickname": nickname,
        "likes_before": int(data.get("LikesbeforeCommand", data.get("before", 0)) or 0),
        "likes_after": int(data.get("LikesafterCommand", data.get("after", 0)) or 0),
        "added_by_api": added,
        "is_api_error": False,
        "error_message": "Достигнут дневной лимит игрока" if (is_success and added == 0) else ""
    }

async def request_like_from_url(url, uid, api_type="sub"):
    t0=time.time()
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url.format(uid=uid), timeout=aiohttp.ClientTimeout(total=API_TIMEOUT), allow_redirects=False) as response:
                if response.status!=200: return None, f"HTTP {response.status}"
                try: data=await response.json(content_type=None)
                except Exception: return None, "API вернул не JSON"
        parsed = parse_zero(data) if api_type == "zero" else parse_sub(data)
        if parsed is None: return None, "Неизвестная структура ответа"
        parsed["_elapsed"]=time.time()-t0
        return parsed, None
    except asyncio.TimeoutError: return None, "Таймаут API"
    except Exception as exc:
        logging.warning("API request failed: %s", type(exc).__name__)
        return None, "Ошибка соединения с API"

async def api_pool_request(uid):
    async with api_pool_lock:
        apis=_enabled_apis()
        if not apis: return None
        try: cur=int(api_pool.get("current",0))
        except: cur=0
        all_apis=api_pool.get("apis",[])
        if not all_apis: return None
        idx=cur % len(all_apis)
        tries=0
        while not all_apis[idx].get("enabled",True) and tries<len(all_apis):
            idx=(idx+1)%len(all_apis); tries+=1
        if not all_apis[idx].get("enabled",True): return None
        item=all_apis[idx]
        item["requests"]=int(item.get("requests",0))+1
        item["sent"]=int(item.get("sent",0))+1
        api_pool["total"]=int(api_pool.get("total",0))+1
        name=item.get("name",f"API {idx+1}")
        api_requests[name]=api_requests.get(name,0)+1
        threshold=int(api_pool.get("threshold", API_ROTATION_DEFAULT) or API_ROTATION_DEFAULT)
        switch = item["requests"] >= threshold
        if switch:
            item["requests"]=0
            next_idx=(idx+1)%len(all_apis)
            api_pool["current"]=next_idx
            api_pool.setdefault("history",[]).insert(0,{"from":name,"to":all_apis[next_idx].get("name","API"),"ts":time.time(),"date":datetime.now().strftime("%d.%m %H:%M")})
            api_pool["history"]=api_pool["history"][:50]
        save_api_pool()
        url=item["url"]; api_type=item.get("type", "sub")
    result, error = await request_like_from_url(url, uid, api_type)
    async with api_pool_lock:
        target=None
        for a in api_pool.get("apis",[]):
            if a.get("name")==name and a.get("url")==url:
                target=a; break
        if target is not None:
            if result is None: target["errors"]=int(target.get("errors",0))+1
            elif result.get("added_by_api",0)>0: target["success"]=int(target.get("success",0))+1
            else: target["zero"]=int(target.get("zero",0))+1
            save_api_pool()
    if result is None:
        logging.error("API %s failed: %s", name, error)
        return {"success":False,"is_api_error":True,"error_message":"Сервис лайков временно недоступен. Попробуйте позже."}
    return result

async def api_like(uid, free=True):
    if api_status.get("likes_frozen"):
        return {"success":False,"is_api_error":True,"error_message":"Сервис временно заморожен."}
    pooled=await api_pool_request(uid)
    if pooled is not None: return pooled
    template = FREE_API if free else (LIKE_API or FREE_API)
    if not template:
        return {"success":False,"is_api_error":True,"error_message":"API не настроен."}
    result, error = await request_like_from_url(template, uid, "sub")
    if result is not None:
        return result
    return {
        "success": False,
        "is_api_error": True,
        "error_message": error or "Ошибка соединения с API"
    }

async def api_thug_free_like(uid):
    return {"success":False,"error_message":"Бесплатный API /bahax отключен."}

async def api_clear():
    if not CLEAR_API: return {"success":False,"error_message":"CLEAR_API не задан"}
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(CLEAR_API, timeout=aiohttp.ClientTimeout(total=60)) as r:
                if r.status!=200: return {"success":False,"error_message":f"HTTP {r.status}"}
                d=await r.json()
    except asyncio.TimeoutError: return {"success":False,"error_message":"Таймаут"}
    except Exception as e: return {"success":False,"error_message":f"Ошибка: {e}"}
    return {"success":True,"status":d.get("status",0),"collections":d.get("collections",{})}

def save_autolike():
    sj(ALF, {"db":autolike.get("db",{}),"report_group":autolike.get("report_group",0),"stats":autolike.get("stats",{})})

def al_add(uid, days, nick="—"):
    u=str(uid)
    if u in autolike["db"]: return False,"already"
    if len(autolike["db"]) >= MAX_AUTOLIKE: return False,"limit"
    autolike["db"][u]={"nick":nick,"days_left":days,"added_date":time.time(),"last_like":0,"total_likes":0,"status":"active"}
    save_autolike(); return True,"ok"

def al_remove(uid):
    u=str(uid)
    if u in autolike["db"]: del autolike["db"][u]; save_autolike(); return True
    return False

def al_toggle(uid):
    u=str(uid)
    if u in autolike["db"]:
        st=autolike["db"][u].get("status","active")
        autolike["db"][u]["status"]="paused" if st=="active" else "active"
        save_autolike(); return autolike["db"][u]["status"]
    return None

def al_get_active():
    return [(u,d) for u,d in autolike["db"].items() if d.get("status")=="active" and d.get("days_left",0)>0]

def autolike_next_free():
    if len(autolike["db"]) < MAX_AUTOLIKE: return 0
    soon=min((d.get("days_left",0) for d in autolike["db"].values()), default=0)
    return max(0, soon*86400)

async def run_autolike(c):
    if autolike.get("running"): return
    autolike["running"]=True
    report_group=autolike.get("report_group",0)
    success=limit=error=0; stopped=False
    try:
        for tid, data in al_get_active():
            if not autolike.get("running"): stopped=True; break
            r=await api_like(int(tid), free=False)
            if r.get("is_api_error"):
                error+=1
                if report_group:
                    try: await c.bot.send_message(report_group, text=f"❌ <b>Ошибка API</b>\n\n🆔 <code>{tid}</code>\n⚠️ {r.get('error_message','?')}", parse_mode="HTML")
                    except: pass
                stopped=True; break
            if r.get("success") and r.get("added_by_api",0)>0:
                success+=1
                if report_group:
                    try: await c.bot.send_message(report_group, text=like_txt(r["nickname"],tid,r["likes_before"],r["likes_after"],r["added_by_api"],"🔄 Авто-лайк"), parse_mode="HTML")
                    except: pass
                autolike["db"][tid]["total_likes"]=autolike["db"][tid].get("total_likes",0)+1
                autolike["db"][tid]["nick"]=r.get("nickname","—")
            else:
                limit+=1
                if report_group:
                    try: await c.bot.send_message(report_group, text=like_txt(r["nickname"],tid,r["likes_before"],r["likes_after"],0,"🔄 Авто-лайк"), parse_mode="HTML")
                    except: pass
            autolike["db"][tid]["last_like"]=time.time()
            autolike["db"][tid]["days_left"]=autolike["db"][tid].get("days_left",0)-1
            if autolike["db"][tid]["days_left"]<=0: del autolike["db"][tid]
    finally:
        save_autolike(); autolike["running"]=False
        st=autolike["stats"]
        st["success"]=st.get("success",0)+success; st["limit"]=st.get("limit",0)+limit
        st["error"]=st.get("error",0)+error; st["total_runs"]=st.get("total_runs",0)+1
        save_autolike()
        if report_group:
            try:
                status="⏹ Остановлен" if stopped else "✅ Завершён"
                await c.bot.send_message(report_group, text=(f"📊 <b>Итог</b>\n\n<blockquote>✅ {success}\n⚠️ {limit}\n❌ {error}\n🔄 {status}</blockquote>"), parse_mode="HTML")
            except: pass
        try: await c.bot.send_message(ADMIN_ID, text=(f"📊 <b>Авто-лайк</b>\n\n<blockquote>✅ {success}\n⚠️ {limit}\n❌ {error}\n📦 В базе: {len(autolike['db'])}</blockquote>"), parse_mode="HTML")
        except: pass

def get_group_balance(gid): return group_balances.get(str(gid),0)
def add_group_balance(gid, amount):
    g=str(gid); group_balances[g]=group_balances.get(g,0)+amount; sj(GBF, group_balances)
def use_group_balance(gid):
    g=str(gid)
    if group_balances.get(g,0)<=0: return False
    group_balances[g]-=1
    if group_balances[g]<=0: del group_balances[g]
    sj(GBF, group_balances); return True
def get_group_owner(gid): return group_buyers.get(str(gid))
def set_group_owner(gid, uid): group_buyers[str(gid)]=uid; sj(GBMF, group_buyers)
def get_group_name(gid): return group_names.get(str(gid),"BAHA 240FPS")
def set_group_name(gid, name): group_names[str(gid)]=name; sj(GNAMEF, group_names)
def add_group_hist(gid, type_, amount, info=""):
    g=str(gid); group_history.setdefault(g,[])
    group_history[g].insert(0,{"type":type_,"amount":amount,"info":info,"ts":time.time(),"date":datetime.now().strftime("%d.%m %H:%M")})
    if len(group_history[g])>100: group_history[g]=group_history[g][:100]
    sj(GHISTF, group_history)
def user_group_list(uid):
    u=str(uid); return [g for g,o in group_buyers.items() if str(o)==u]

def ld_all():
    global allowed_groups, group_users, group_user_limits, user_history, banned_users
    global ad_channels, tickets, ticket_counter, promocodes, keys, logs
    global phones, api_status, allowed_users, promo_activations, chat_messages
    global admin_settings, dice_game, gift_claimed, autolike
    global group_balances, group_buyers, group_names, group_history, user_limits
    allowed_groups=lj(GF,{}); group_users=lj(GUF,{})
    group_user_limits=lj(GLF,{}); user_history=lj(HF,{})
    banned_users=set(lj(BF,[])); ad_channels=lj(ACHF,[])
    tickets=lj(TF,{}); ticket_counter=lj(TCF,0)
    promocodes=lj(PRF,{}); keys=lj(KEYSF,{})
    logs=lj(LOGSF,[]); phones=lj(PHONESF,{})
    user_limits=lj(LF,{}); api_status=lj(AF,{"likes_frozen":False})
    allowed_users=set(lj(UF,[])); promo_activations=lj(PAF,{})
    chat_messages=lj(CMF,{})
    admin_settings=lj(AF2,{"notify_chats":True,"hiro_price":2,"group_price":2,"thug_free_enabled":False,"thug_channels":[], "test_uid":"14556644333"})
    admin_settings.setdefault("thug_free_enabled", False); admin_settings.setdefault("thug_channels", [])
    admin_settings.setdefault("hiro_price",2); admin_settings.setdefault("group_price",2)
    admin_settings.setdefault("test_uid", "14556644333")
    dice_game=lj(DGF,{}); gift_claimed=set(lj(GCF,[]))
    al_data=lj(ALF,{})
    autolike={"db":al_data.get("db",{}),"report_group":al_data.get("report_group",0),"running":False,"stats":al_data.get("stats",{"success":0,"limit":0,"error":0,"total_runs":0})}
    group_balances=lj(GBF,{}); group_buyers=lj(GBMF,{})
    group_names=lj(GNAMEF,{}); group_history=lj(GHISTF,{})
    _normalize_keys(); load_admins(); load_api_pool()

def like_txt(n, uid, b, a, add, t="LIKE SUCCESS"):
    h=tg(E_HIRO,"⚡"); nn=tg(E_NICK,"👤"); u=tg(E_UID,"🆔")
    bb=tg(E_BEF,"📉"); aa=tg(E_ADD,"❤️"); af=tg(E_AFT,"📈")
    if add>0:
        return (f"{h} <b>{t}</b>\n\n<blockquote>{nn} Ник: <b>{n}</b>\n{u} UID: <code>{uid}</code>\n\n{bb} Было: <b>{b}</b>\n{aa} Добавлено: <b>+{add}</b>\n{af} Стало: <b>{a}</b></blockquote>")
    l=tg(E_LIM,"🚫"); tr=tg(E_TRY,"🔄")
    return (f"{h} <b>{t}</b>\n\n<blockquote>{nn} Ник: <b>{n}</b>\n{u} UID: <code>{uid}</code>\n\n{l} <b>Лимит игрока исчерпан</b>\n\n{tr} Попробуйте завтра или укажите другой UID.</blockquote>")

def buy_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Купить доступ", url=BUY_LINK, style="danger", icon_custom_emoji_id=E_MONEY)]])

def usr_kb(uid=None):
    b=[[InlineKeyboardButton("Рефералка", callback_data="user_ref", style="success", icon_custom_emoji_id="5859270552153231910"), InlineKeyboardButton("Промокод", callback_data="user_promo", style="success", icon_custom_emoji_id="5970074171449808121")]]
    if uid: b.append([InlineKeyboardButton("Мои группы", callback_data="user_groups", style="primary", icon_custom_emoji_id=E_CMD)])
    b.append([InlineKeyboardButton("Пополнить баланс", callback_data="user_topup", style="success", icon_custom_emoji_id=E_STAR)])
    b.append([InlineKeyboardButton("Профиль", callback_data="user_me", style="primary", icon_custom_emoji_id="5341690850835459250"), InlineKeyboardButton("Статус", callback_data="user_status", style="primary", icon_custom_emoji_id="5884161133174067365")])
    b.append([InlineKeyboardButton("Написать админу", callback_data="user_ticket", style="primary", icon_custom_emoji_id="5861680977994060034")])
    if uid:
        if has_key(uid):
            exp=get_key_expire_min(uid); lbl=f"⭐ Premium до {fmt_date(exp)}" if exp>0 else "⭐ Premium (без срока)"
            b.append([InlineKeyboardButton(lbl, callback_data="user_key_panel", style="success", icon_custom_emoji_id="5956031393623445676")])
        else: b.append([InlineKeyboardButton("🔑 Активировать ключ доступа", callback_data="user_key_input", style="success", icon_custom_emoji_id="5956031393623445676")])
        key_row=[]
        if gift_available(uid): key_row.append(InlineKeyboardButton("Подарок за старт", callback_data="gift_start", style="success", icon_custom_emoji_id=E_PRM))
        if key_row: b.append(key_row)
    b.append([InlineKeyboardButton("Кубик удачи", callback_data="dice_menu", style="primary", icon_custom_emoji_id="5260547274957672345")])
    b.append([InlineKeyboardButton("Купить доступ", url=BUY_LINK, style="danger", icon_custom_emoji_id=E_MONEY)])
    b.append([InlineKeyboardButton("🛒 Магазин ботов", url=SHOP_LINK, style="success")])
    if uid and is_admin(uid): b.insert(0, [InlineKeyboardButton("🔐 Админ-панель", callback_data="adm_panel", style="danger", icon_custom_emoji_id=E_ADM)])
    return InlineKeyboardMarkup(b)

def topup_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("1 шт", callback_data="topup_1", style="success"), InlineKeyboardButton("5 шт", callback_data="topup_5", style="success")],[InlineKeyboardButton("10 шт", callback_data="topup_10", style="success"), InlineKeyboardButton("20 шт", callback_data="topup_20", style="success")],[InlineKeyboardButton("✏️ Своё число", callback_data="topup_custom", style="primary")],[InlineKeyboardButton("Назад", callback_data="user_back", style="primary")]])

def key_panel_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Использовать", callback_data="key_use", style="success", icon_custom_emoji_id=E_KEY)],[InlineKeyboardButton("Статистика", callback_data="key_stat", style="primary", icon_custom_emoji_id=E_ST), InlineKeyboardButton("История", callback_data="key_hist", style="primary", icon_custom_emoji_id=E_HIRO)],[InlineKeyboardButton("Назад в меню", callback_data="user_back", style="primary", icon_custom_emoji_id=E_CMD)]])

def promo_panel_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Использовать промокод", callback_data="promo_use", style="success", icon_custom_emoji_id=E_PRM)],[InlineKeyboardButton("Статистика", callback_data="promo_stat", style="primary", icon_custom_emoji_id=E_ST)],[InlineKeyboardButton("Назад в меню", callback_data="user_back", style="primary", icon_custom_emoji_id=E_CMD)]])

def dice_menu_kb(uid):
    can=dice_can_roll(uid); b=[]
    if can: b.append([InlineKeyboardButton("Бросить кубик", callback_data="dice_roll", style="success", icon_custom_emoji_id="5260547274957672345")])
    else: b.append([InlineKeyboardButton(f"Через {fmt_time_left(dice_time_left(uid))}", callback_data="noop", style="danger", icon_custom_emoji_id=E_TIME)])
    if dice_balance(uid)>0: b.append([InlineKeyboardButton("Использовать накрутку", callback_data="dice_use", style="success", icon_custom_emoji_id=E_ADD)])
    b.append([InlineKeyboardButton("Назад в меню", callback_data="user_back", style="primary", icon_custom_emoji_id=E_CMD)])
    return InlineKeyboardMarkup(b)

def adm_kb():
    notif=admin_settings.get("notify_chats", True)
    notif_btn=InlineKeyboardButton("Уведомления: ВКЛ" if notif else "Уведомления: ВЫКЛ", callback_data="adm_notify_tgl", style="success" if notif else "danger", icon_custom_emoji_id=E_BC if notif else E_ERR)
    rows=[
        [InlineKeyboardButton("Ключи", callback_data="adm_keys", style="primary", icon_custom_emoji_id=E_KEY), InlineKeyboardButton("Номера", callback_data="adm_phones", style="primary", icon_custom_emoji_id=E_PHONE)],
        [InlineKeyboardButton("Чаты юзеров", callback_data="adm_chats", style="primary", icon_custom_emoji_id=E_USR), InlineKeyboardButton("Промокоды", callback_data="adm_promo", style="primary", icon_custom_emoji_id=E_PRM)],
        [InlineKeyboardButton("Группы (B2B)", callback_data="adm_groups", style="success", icon_custom_emoji_id=E_CMD), InlineKeyboardButton("Статистика", callback_data="adm_stats", style="primary", icon_custom_emoji_id=E_ST)],
        [InlineKeyboardButton("Авто-лайк", callback_data="adm_autolike", style="success", icon_custom_emoji_id=E_HIRO), InlineKeyboardButton("Цена /like", callback_data="adm_hiro_price", style="success", icon_custom_emoji_id=E_PRM)],
        [InlineKeyboardButton("Цена групп", callback_data="adm_group_price", style="success", icon_custom_emoji_id=E_MONEY), InlineKeyboardButton("Логи", callback_data="adm_logs", style="primary", icon_custom_emoji_id=E_LOG)],
        [InlineKeyboardButton("Фото успеха", callback_data="adm_set_hiro_photo", style="primary", icon_custom_emoji_id=E_PHOTO), InlineKeyboardButton("Фото 0 лайков", callback_data="adm_set_hiro_error_photo", style="danger", icon_custom_emoji_id=E_PHOTO)],
        [InlineKeyboardButton("Фото меню", callback_data="adm_set_photo", style="primary", icon_custom_emoji_id=E_PHOTO)], [notif_btn],
        [InlineKeyboardButton("Бесплатные /bahax: ВКЛ" if admin_settings.get("thug_free_enabled",False) else "Бесплатные /bahax: ВЫКЛ", callback_data="adm_thug_free_tgl", style="success" if admin_settings.get("thug_free_enabled",False) else "danger", icon_custom_emoji_id=E_HIRO)],
        [InlineKeyboardButton("Подписки для /bahax", callback_data="adm_thug_channels", style="primary", icon_custom_emoji_id=E_BC)],
        [InlineKeyboardButton("Рассылка", callback_data="adm_bc", style="primary", icon_custom_emoji_id=E_BC), InlineKeyboardButton("API", callback_data="adm_api", style="primary", icon_custom_emoji_id=E_HI)],
        [InlineKeyboardButton("Обновить API", callback_data="adm_upd_api", style="primary", icon_custom_emoji_id=E_TRY), InlineKeyboardButton("Бан", callback_data="adm_ban", style="danger", icon_custom_emoji_id=E_LIM)],
        [InlineKeyboardButton("Реклама", callback_data="adm_ads", style="primary", icon_custom_emoji_id=E_BC), InlineKeyboardButton("Игрок", callback_data="adm_edit", style="primary", icon_custom_emoji_id=E_USR)],
        [InlineKeyboardButton("Администраторы", callback_data="adm_admins", style="primary", icon_custom_emoji_id=E_ADM)],
        [InlineKeyboardButton("API менеджер", callback_data="adm_api_manager", style="primary", icon_custom_emoji_id=E_HI)],
        [InlineKeyboardButton(f"⚙️ Тестовый ID: {admin_settings.get('test_uid', '14556644333')}", callback_data="adm_set_test_uid", style="primary", icon_custom_emoji_id=E_USR)],
    ]
    return InlineKeyboardMarkup(rows)

def adm_back(): return InlineKeyboardMarkup([[InlineKeyboardButton("Назад", callback_data="adm_back", style="primary", icon_custom_emoji_id=E_CMD)]])

def chat_user_kb(target):
    return InlineKeyboardMarkup([[InlineKeyboardButton("История накруток", callback_data=f"chat_hist_{target}", style="primary", icon_custom_emoji_id=E_HIST), InlineKeyboardButton("Доступ", callback_data=f"chat_acc_{target}", style="primary", icon_custom_emoji_id=E_KEY)],[InlineKeyboardButton("Вся переписка", callback_data=f"chat_view_{target}", style="primary", icon_custom_emoji_id=E_TKT)],[InlineKeyboardButton("Написать", callback_data=f"chat_reply_{target}", style="success", icon_custom_emoji_id=E_USR)],[InlineKeyboardButton("К списку чатов", callback_data="adm_chats", style="primary", icon_custom_emoji_id=E_CMD)]])

def bc_preview_kb(): return InlineKeyboardMarkup([[InlineKeyboardButton("Отправить всем", callback_data="bc_send", style="success", icon_custom_emoji_id=E_BC)],[InlineKeyboardButton("Отмена", callback_data="bc_cancel", style="danger", icon_custom_emoji_id=E_LIM)]])
def phone_kb(): return {"keyboard": [[{"text":"📱 Поделиться номером","request_contact":True}]],"resize_keyboard":True,"one_time_keyboard":True}

def autolike_kb():
    running=autolike.get("running", False); active=sum(1 for d in autolike.get("db",{}).values() if d.get("status")=="active" and d.get("days_left",0)>0)
    b=[]
    if running: b.append([InlineKeyboardButton("Идёт...", callback_data="noop", style="primary", icon_custom_emoji_id=E_TIME)])
    else: b.append([InlineKeyboardButton(f"Запустить ({active})", callback_data="al_start", style="success" if active>0 else "primary", icon_custom_emoji_id=E_TRY)])
    if len(autolike.get("db",{})) >= MAX_AUTOLIKE: b.append([InlineKeyboardButton(f"⚠️ Лимит {MAX_AUTOLIKE} достигнут", callback_data="noop", style="danger", icon_custom_emoji_id=E_LIM)])
    else: b.append([InlineKeyboardButton("Добавить UID", callback_data="al_add", style="success", icon_custom_emoji_id=E_ADD)])
    b.append([InlineKeyboardButton(f"Список ({len(autolike.get('db',{}))}/{MAX_AUTOLIKE})", callback_data="al_list", style="primary", icon_custom_emoji_id=E_USR), InlineKeyboardButton("Статистика", callback_data="al_stats", style="primary", icon_custom_emoji_id=E_ST)])
    b.append([InlineKeyboardButton("Настроить группу", callback_data="al_setgroup", style="primary", icon_custom_emoji_id=E_CMD)])
    b.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary", icon_custom_emoji_id=E_CMD)])
    return InlineKeyboardMarkup(b)

def al_uid_kb(uid):
    d=autolike.get("db",{}).get(str(uid),{}); toggle_txt="Пауза" if d.get("status","active")=="active" else "Активировать"
    return InlineKeyboardMarkup([[InlineKeyboardButton("+1", callback_data=f"al_uid_add_1_{uid}", style="success", icon_custom_emoji_id=E_ADD), InlineKeyboardButton("+7", callback_data=f"al_uid_add_7_{uid}", style="success", icon_custom_emoji_id=E_ADD), InlineKeyboardButton("+30", callback_data=f"al_uid_add_30_{uid}", style="success", icon_custom_emoji_id=E_ADD)],[InlineKeyboardButton("-1", callback_data=f"al_uid_sub_1_{uid}", style="danger", icon_custom_emoji_id=E_LIM), InlineKeyboardButton(toggle_txt, callback_data=f"al_uid_tgl_{uid}", style="primary", icon_custom_emoji_id=E_TRY)],[InlineKeyboardButton("Удалить", callback_data=f"al_uid_del_{uid}", style="danger", icon_custom_emoji_id=E_ERR)],[InlineKeyboardButton("К списку", callback_data="al_list", style="primary", icon_custom_emoji_id=E_CMD)]])

def groups_list_kb(uid):
    b=[[InlineKeyboardButton(f"{'🟢' if get_group_balance(g)>0 else '🔴'} {g} — {get_group_balance(g)} | {get_group_name(g)[:15]}", callback_data=f"grp_view_{g}", style="primary")] for g in user_group_list(uid)[:20]]
    b.append([InlineKeyboardButton("➕ Добавить группу", callback_data="grp_add", style="success", icon_custom_emoji_id=E_ADD)]); b.append([InlineKeyboardButton("Назад", callback_data="user_back", style="primary", icon_custom_emoji_id=E_CMD)])
    return InlineKeyboardMarkup(b)

def group_panel_kb(gid):
    return InlineKeyboardMarkup([[InlineKeyboardButton("➕ Купить ещё", callback_data=f"grp_buy_{gid}", style="success", icon_custom_emoji_id=E_STAR)],[InlineKeyboardButton("📥 Перелить с личного", callback_data=f"grp_transfer_in_{gid}", style="primary", icon_custom_emoji_id=E_ADD), InlineKeyboardButton("📤 Вывести на личный", callback_data=f"grp_transfer_out_{gid}", style="primary", icon_custom_emoji_id=E_TRY)],[InlineKeyboardButton("⚙️ Настроить название", callback_data=f"grp_setname_{gid}", style="primary", icon_custom_emoji_id=E_CMD), InlineKeyboardButton("📜 История", callback_data=f"grp_hist_{gid}", style="primary", icon_custom_emoji_id=E_HIST)],[InlineKeyboardButton("🗑 Удалить группу", callback_data=f"grp_del_{gid}", style="danger", icon_custom_emoji_id=E_ERR)],[InlineKeyboardButton("◀️ К группам", callback_data="user_groups", style="primary", icon_custom_emoji_id=E_CMD)]])

def group_buy_confirm_kb(gid, amount, price): return InlineKeyboardMarkup([[InlineKeyboardButton(f"✅ Оплатить {price} ⭐", callback_data=f"grp_pay_{gid}_{amount}", style="success")],[InlineKeyboardButton("❌ Отмена", callback_data=f"grp_view_{gid}", style="danger")]])
def group_delete_confirm_kb(gid): return InlineKeyboardMarkup([[InlineKeyboardButton("✅ Да, удалить", callback_data=f"grp_del_confirm_{gid}", style="danger")],[InlineKeyboardButton("❌ Отмена", callback_data=f"grp_view_{gid}", style="primary")]])
def cancel_kb(cb="user_back"): return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data=cb, style="danger", icon_custom_emoji_id=E_LIM)]])

async def show_screen(u, c, text, kb=None, parse_mode="HTML", disable_preview=False, delete_user_msg=False, photo_id=None):
    chat_id=u.effective_chat.id
    if u.callback_query:
        try: await u.callback_query.message.delete()
        except: pass
    old=menu_messages.get(chat_id)
    if old:
        try: await c.bot.delete_message(chat_id=chat_id, message_id=old)
        except: pass
    if delete_user_msg and u.message:
        try: await u.message.delete()
        except: pass
    if photo_id:
        try:
            msg=await c.bot.send_photo(chat_id=chat_id, photo=photo_id, caption=text, reply_markup=kb, parse_mode=parse_mode)
            menu_messages[chat_id]=msg.message_id; return msg
        except: pass
    kwargs={"chat_id":chat_id,"text":text,"parse_mode":parse_mode}
    if kb: kwargs["reply_markup"]=kb
    if disable_preview: kwargs["disable_web_page_preview"]=True
    msg=await c.bot.send_message(**kwargs); menu_messages[chat_id]=msg.message_id; return msg

def main_menu_text(uid):
    un=phones.get(str(uid),{}).get("username",""); bal=get_total_access(uid)
    premium = "⭐ Premium" if has_key(uid) else "🔑 Нет ключа"; api_st = "🟢 API ONLINE" if not api_status.get("likes_frozen") else "🔴 API OFFLINE"
    return (f"🤖 <b>bahaX | Главное меню</b>\n👤 {f'@{un}' if un else '—'}\n💰 Баланс: <b>{bal}</b> накруток\n{premium} · {api_st}")

async def send_main_menu(u, c): await show_screen(u, c, main_menu_text(u.effective_user.id), usr_kb(u.effective_user.id), photo_id=lj(PHOTOF,{}).get("main"))

def _get_bot_from_update_or_context(u_or_c):
    """Получает Bot и из CallbackContext, и из Update (у Update нет свойства .bot)."""
    bot = getattr(u_or_c, "bot", None)
    if bot is not None:
        return bot
    getter = getattr(u_or_c, "get_bot", None)
    if callable(getter):
        return getter()
    bot = getattr(u_or_c, "_bot", None)
    if bot is not None:
        return bot
    raise RuntimeError("Не удалось получить экземпляр Telegram Bot из Update/Context")


async def send_like_result(u_or_c, chat_id, text, reply_markup=None):
    bot = _get_bot_from_update_or_context(u_or_c)
    photos=lj(PHOTOF,{}); photo_id=photos.get("hiro_result"); media_type=photos.get("hiro_result_type","photo")
    if photo_id:
        try:
            if media_type=="animation": return await bot.send_animation(chat_id=chat_id, animation=photo_id, caption=text, reply_markup=reply_markup, parse_mode="HTML")
            return await bot.send_photo(chat_id=chat_id, photo=photo_id, caption=text, reply_markup=reply_markup, parse_mode="HTML")
        except Exception:
            logging.exception("Не удалось отправить медиа результата лайков")
    return await bot.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup, parse_mode="HTML")


async def send_like_limit_result(u_or_c, chat_id, nickname, target_uid):
    bot = _get_bot_from_update_or_context(u_or_c)
    photos=lj(PHOTOF,{}); media_id=photos.get("hiro_error"); media_type=photos.get("hiro_error_type","photo")
    safe_nickname=html.escape(str(nickname or "Игрок"))
    text=(f"⚠️ <b>Лимит лайков исчерпан</b>\n\n👤 Игрок: <b>{safe_nickname}</b>\n🆔 UID: <code>{html.escape(str(target_uid))}</code>\n\nНа сегодняшний день этот игрок достиг максимального лимита лайков.\nПопробуйте другой ID или повторите попытку немного позже.")
    if media_id:
        try:
            if media_type=="animation": return await bot.send_animation(chat_id=chat_id, animation=media_id, caption=text, parse_mode="HTML")
            return await bot.send_photo(chat_id=chat_id, photo=media_id, caption=text, parse_mode="HTML")
        except Exception:
            logging.exception("Не удалось отправить медиа 0-likes")
    return await bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")


def thug_sub_kb(channels):
    rows=[]
    for ch in channels:
        link = str(ch) if str(ch).startswith("https://t.me/") else f"https://t.me/{str(ch).lstrip('@')}"
        rows.append([InlineKeyboardButton("Подписаться", url=link, style="primary")])
    rows.append([InlineKeyboardButton("Я подписался, проверить", callback_data="thug_check_sub", style="success")])
    return InlineKeyboardMarkup(rows)

async def check_thug_subscriptions(bot, user_id):
    missing=[]
    for channel in list(admin_settings.get("thug_channels",[]) or []):
        try:
            member=await bot.get_chat_member(channel, user_id)
            if member.status not in ("member","administrator","creator"): missing.append(channel)
        except Exception as exc: logging.warning("Sub check fail %s: %s", channel, exc); missing.append(channel)
    return missing

async def run_pending_thug(context, user_id):
    pending=pending_thug.pop(user_id, None)
    if not pending: return
    chat_id, target_uid = pending["chat_id"], pending["target_uid"]
    status_msg=await context.bot.send_message(chat_id, "⏳ Подписка подтверждена. Запрашиваю бесплатные лайки...")
    result=await api_thug_free_like(target_uid)
    if not result.get("success") or result.get("added_by_api",0)<=0:
        await status_msg.edit_text(f"❌ Не удалось выдать бесплатные лайки.\n{result.get('error_message','Попробуй позже.')}"); return
    add_hist(user_id,"/bahax",target_uid,f"+{result['added_by_api']}"); add_log(f"/bahax: {user_id} → {target_uid} (+{result['added_by_api']})")
    try: await status_msg.delete()
    except: pass
    await send_like_result(context, chat_id, like_txt(result["nickname"], target_uid, result["likes_before"], result["likes_after"], result["added_by_api"], "bahaX Бесплатные лайки"))

async def exp_check(c):
    now=time.time()
    for k, ud in list(keys.items()):
        if not isinstance(ud, dict) or "keys" not in ud: continue
        new_list=[]
        for entry in ud["keys"]:
            if entry.get("expire",0)>0 and now>=entry["expire"]:
                try: await c.bot.send_message(int(k), text=f"🔔 <b>Ключ «{entry.get('name','')}» истёк!</b>", parse_mode="HTML")
                except: pass
            else: new_list.append(entry)
        if new_list: keys[k]["keys"]=new_list
        else: del keys[k]
    sj(KEYSF, keys)
    for u_, pd in list(promo_activations.items()):
        if pd.get("expire",0)>0 and now>=pd["expire"]:
            try: await c.bot.send_message(int(u_), text=f"🔔 <b>Промокод истёк!</b>\n\nКод: <code>{pd.get('code','')}</code>", parse_mode="HTML")
            except: pass
            del promo_activations[u_]
    sj(PAF, promo_activations)

async def do_broadcast(c, kind, photo_id=None, caption=None, text=None):
    total=len(phones); sent=blocked=failed=0
    for uu in list(phones.keys()):
        try:
            if kind=="photo":
                if caption: await c.bot.send_photo(chat_id=int(uu), photo=photo_id, caption=caption, parse_mode="HTML")
                else: await c.bot.send_photo(chat_id=int(uu), photo=photo_id)
            elif kind=="text": await c.bot.send_message(chat_id=int(uu), text=text, parse_mode="HTML")
            sent+=1
        except Exception as e:
            err=str(e)
            if "blocked" in err.lower() or "chat not found" in err.lower() or "user is deactivated" in err.lower(): blocked+=1
            else: failed+=1
        await asyncio.sleep(BC_DELAY)
    return total, sent, blocked, failed

async def pre_checkout_callback(u, c):
    query=u.pre_checkout_query
    try:
        logging.info("Stars pre-checkout: user=%s payload=%s cur=%s amt=%s", query.from_user.id, query.invoice_payload, query.currency, query.total_amount)
        if query.currency!="XTR" or query.total_amount<=0:
            await query.answer(ok=False, error_message="Ошибка данных платежа."); return
        await query.answer(ok=True)
    except Exception:
        logging.exception("pre_checkout failed")
        try: await query.answer(ok=False, error_message="Не удалось подтвердить оплату.")
        except Exception: logging.exception("Could not send pre-checkout failure")

async def successful_payment_callback(u, c):
    payload=u.message.successful_payment.invoice_payload
    if payload.startswith("hiro_"):
        parts=payload.split("_")
        if len(parts)>=2:
            action=parts[1]
            if action=="buy":
                tid=parts[2]; add_paid_balance(u.effective_user.id, 1)
                st=user_states.get(u.effective_user.id, {})
                if st.get("action")=="wait_pay" and st.get("msg_id") and st.get("chat_id"):
                    try: await c.bot.delete_message(chat_id=st["chat_id"], message_id=st["msg_id"])
                    except: pass
                    user_states.pop(u.effective_user.id, None)
                await u.message.reply_text(f"✅ <b>Оплата {u.message.successful_payment.total_amount} ⭐ прошла!</b>\n\n<blockquote>Тебе начислена <b>1 накрутка</b> на баланс.</blockquote>\n\n💡 Напиши в группе <code>/like {tid}</code>, и бот её использует.", parse_mode="HTML")
            elif action=="topup":
                amount=int(parts[2]); add_paid_balance(u.effective_user.id, amount)
                await u.message.reply_text(f"✅ <b>Оплата {u.message.successful_payment.total_amount} ⭐ прошла!</b>\n\n<blockquote>Баланс пополнен на <b>{amount}</b> накруток.</blockquote>", parse_mode="HTML")
            elif action=="group":
                gid=parts[2]; amount=int(parts[3]); add_group_balance(gid, amount); add_group_hist(gid,"buy",amount,f"Оплата {u.message.successful_payment.total_amount} ⭐")
                await u.message.reply_text(f"✅ <b>Оплата {u.message.successful_payment.total_amount} ⭐ прошла!</b>\n\n<blockquote>Группа <code>{gid}</code> пополнена на <b>{amount}</b> накруток.</blockquote>", parse_mode="HTML")
                try: await c.bot.send_message(int(gid), text=f"✅ <b>Группа оплачена!</b>\n\nБаланс пополнен на <b>{amount}</b> накруток.", parse_mode="HTML")
                except: pass

async def send_stars_invoice(c, chat_id, payload_type, price, tid=None, gid=None, amount=None):
    if price<=0: raise ValueError("Цена должна быть больше 0")
    if payload_type.startswith("buy_"): payload=f"hiro_buy_{tid}"; title="BAHA 240FPS - Накрутка"; desc=f"1 накрутка на UID: {tid}"
    elif payload_type.startswith("topup_"): amt=payload_type.split("_")[1]; payload=f"hiro_topup_{amt}"; title="BAHA 240FPS - Пополнение"; desc=f"Пополнение баланса на {amt} накруток"
    elif payload_type.startswith("group_"): payload=f"hiro_group_{gid}_{amount}"; title="BAHA 240FPS - Для группы"; desc=f"{amount} накруток для группы {gid}"
    else: raise ValueError(f"Неизвестный тип: {payload_type}")
    await c.bot.send_invoice(chat_id=chat_id, title=title, description=desc, payload=payload, provider_token="", currency="XTR", prices=[LabeledPrice(label="Оплата", amount=int(price))], start_parameter="hiro_pay")

async def cmd_start(u, c):
    uid=u.effective_user.id
    if u.effective_message and u.effective_message.contact: await handle_contact(u, c); return
    if uid in banned_users: await u.effective_message.reply_text("🚫 Доступ ограничен."); return
    phones.setdefault(str(uid),{}); phones[str(uid)].setdefault("username", u.effective_user.username or ""); phones[str(uid)].setdefault("name", u.effective_user.full_name or ""); phones[str(uid)].setdefault("date", datetime.now().strftime("%d.%m.%Y %H:%M"))
    sj(PHONESF, phones)
    if not await chk_sub(u, c): return
    if not await chk_phone(u, c): return
    await send_main_menu(u, c)

async def chk_sub(u, c):
    uid=u.effective_user.id; chs=list(ad_channels or [])
    if not chs: return True
    ns=[]
    for ch in chs:
        try:
            m=await c.bot.get_chat_member(ch, uid)
            if m.status not in ["member","administrator","creator"]: ns.append(ch)
        except Exception as e: logging.warning("Не удалось проверить подписку %s: %s", ch, e); ns.append(ch)
    if not ns: return True
    b=[[InlineKeyboardButton("Подписаться", url=f"https://t.me/{ch[1:]}" if ch.startswith("@") else f"https://t.me/{ch}", style="primary")] for ch in ns]
    b.append([InlineKeyboardButton("Я подписался, проверить", callback_data="check_sub", style="success")])
    txt="🔒 <b>Требуется подписка на каналы</b>\n\n<blockquote>Подпишитесь на все каналы и нажмите «Я подписался, проверить».</blockquote>"
    markup=InlineKeyboardMarkup(b)
    if u.callback_query:
        try: await u.callback_query.message.edit_text(txt, reply_markup=markup, parse_mode="HTML")
        except Exception: await u.callback_query.message.reply_text(txt, reply_markup=markup, parse_mode="HTML")
    elif u.message: await u.message.reply_text(txt, reply_markup=markup, parse_mode="HTML")
    return False

async def chk_phone(u, c):
    uid=str(u.effective_user.id)
    if uid in phones and phones[uid].get("phone"): return True
    txt=(f"{tg(E_PHONE,'📱')} <b>Отправьте свой номер телефона</b>\n\n<blockquote>Для использования бота нужно поделиться номером.\nНажмите кнопку ниже 👇</blockquote>\n\n🔒 <b>Ваша безопасность:</b>\n<blockquote>• Номер НЕ передаётся третьим лицам\n• НЕ используется для спама\n• Хранится в защищённой базе</blockquote>")
    if u.message: await u.message.reply_text(txt, reply_markup=phone_kb(), parse_mode="HTML")
    elif u.callback_query: await u.callback_query.message.reply_text(txt, reply_markup=phone_kb(), parse_mode="HTML")
    return False

async def handle_contact(u, c):
    contact=u.effective_message.contact
    if not contact or contact.user_id != u.effective_user.id: await u.effective_message.reply_text("❌ Нужно отправить свой номер через кнопку."); return
    uid=str(u.effective_user.id)
    phones.setdefault(uid,{}); phones[uid]["phone"]=contact.phone_number; phones[uid]["username"]=u.effective_user.username or phones[uid].get("username",""); phones[uid]["name"]=u.effective_user.full_name or phones[uid].get("name",""); phones[uid].setdefault("date", datetime.now().strftime("%d.%m.%Y %H:%M"))
    sj(PHONESF, phones)
    await u.effective_message.reply_text("✅ Номер сохранён!", reply_markup={"remove_keyboard":True})
    await send_main_menu(u, c)

async def cmd_me(u, c):
    uid=u.effective_user.id; uid_s=str(uid); un=u.effective_user.username or u.effective_user.first_name
    text=(f"{tg(E_USR,'👤')} <b>Профиль</b>\n\n<blockquote>🆔 ID: <code>{uid}</code>\n📛 @{un}\n💰 Баланс: <b>{get_total_access(uid)}</b>\n🔑 Ключей активно: <b>{len(_active_key_entries(uid))}</b></blockquote>")
    await show_screen(u, c, text, InlineKeyboardMarkup([[InlineKeyboardButton("Назад", callback_data="user_back", style="primary")]]))

async def cmd_getid(u, c):
    if not u.effective_chat.type in ("group","supergroup"): await u.effective_message.reply_text("Эта команда работает только в группах."); return
    await u.effective_message.reply_text(f"🆔 ID этой группы: <code>{u.effective_chat.id}</code>", parse_mode="HTML")

async def cmd_group(u, c):
    uid=u.effective_user.id
    if not c.args: await u.effective_message.reply_text("Использование: /group <ID>"); return
    target=c.args[0]
    if not target.lstrip("-").isdigit(): await u.effective_message.reply_text("❌ ID должен быть числом."); return
    if is_admin(uid) and len(c.args)>=2 and c.args[1].isdigit():
        amount=int(c.args[1]); add_group_balance(target, amount); add_group_hist(target,"buy",amount,f"Админ {uid} начислил")
        await u.effective_message.reply_text(f"✅ Начислено {amount} на группу {target}"); return
    if str(target) in group_buyers and str(group_buyers[target])!=str(uid) and not is_admin(uid): await u.effective_message.reply_text("❌ Группа уже привязана к другому владельцу."); return
    set_group_owner(target, uid)
    await u.effective_message.reply_text(f"✅ Группа <code>{target}</code> привязана к тебе.", parse_mode="HTML")

async def _process_like(u, c, source="like"):
    uid=u.effective_user.id
    if uid in banned_users: await u.effective_message.reply_text("🚫 Доступ ограничен."); return
    if not c.args: await u.effective_message.reply_text(f"Использование: /{source} UID"); return
    target_uid=c.args[0].strip()
    if not target_uid.isdigit() or not (5<=len(target_uid)<=15): await u.effective_message.reply_text("❌ Проверь UID. Нужен числовой UID (5–15 цифр)."); return
    if not has_key(uid) and not has_promo(uid) and get_paid_balance(uid)<=0 and get_gift_balance(uid)<=0 and dice_balance(uid)<=0:
        if u.effective_chat.type in ("group","supergroup"):
            try:
                await c.bot.send_message(chat_id=uid, text=("💳 <b>Недостаточно баланса</b>\n\nОткрой бота в личке, чтобы пополнить баланс или активировать ключ.\n\n" f"👉 @{BOT_USERNAME}"), parse_mode="HTML")
                await u.effective_message.reply_text("💬 Написал тебе в личку.")
            except Exception: await u.effective_message.reply_text(f"⚠️ Не могу написать в личку. Открой @{BOT_USERNAME} и нажми /start.")
            return
        await u.effective_message.reply_text("💳 Нет доступных накруток. Активируй ключ или пополни баланс."); return
    status_msg = await u.effective_message.reply_text("⏳ Запрашиваю лайки...")
    try:
        result = await api_like(target_uid, free=True)
    except Exception as e:
        try: await status_msg.delete()
        except: pass
        await u.effective_message.reply_text(f"❌ Ошибка при запросе к API:\n<code>{e}</code>", parse_mode="HTML"); return
    try: await status_msg.delete()
    except: pass
    if result.get("is_api_error"):
        await u.effective_message.reply_text(f"⚠️ Сервис лайков недоступен.\n\nПричина: <i>{result.get('error_message', 'Неизвестно')}</i>\n\nСписание не произведено.", parse_mode="HTML"); return
    if not result.get("success"): await send_like_limit_result(u, u.effective_chat.id, result.get("nickname", "Игрок"), target_uid); return
    added = result.get("added_by_api", 0)
    if added<=0: await send_like_limit_result(u, u.effective_chat.id, result.get("nickname", "Игрок"), target_uid); return
    ok = await consume_activation(uid)
    if not ok: await u.effective_message.reply_text("⚠️ Баланс закончился в процессе. Списание не выполнено."); return
    add_hist(uid, f"/{source}", target_uid, f"+{added}"); add_log(f"/{source}: {uid} → {target_uid} (+{added})")
    await send_like_result(u, u.effective_chat.id, like_txt(result["nickname"], target_uid, result["likes_before"], result["likes_after"], added, "LIKE SUCCESS"))

async def cmd_like(u, c): await _process_like(u, c, "like")
async def cmd_hiro(u, c): await _process_like(u, c, "hiro")

async def cmd_thug(u, c):
    user_id=u.effective_user.id
    if user_id in banned_users: await u.effective_message.reply_text("🚫 Доступ ограничен."); return
    if not admin_settings.get("thug_free_enabled", False): await u.effective_message.reply_text("⛔ Бесплатные лайки сейчас отключены."); return
    if not c.args: await u.effective_message.reply_text("Использование: /bahax UID"); return
    target_uid=c.args[0].strip()
    if not target_uid.isdigit() or not (5<=len(target_uid)<=15): await u.effective_message.reply_text("❌ Проверь UID."); return
    missing=await check_thug_subscriptions(c.bot, user_id)
    pending_thug[user_id]={"chat_id": u.effective_chat.id, "target_uid": target_uid}
    if missing:
        await u.effective_message.reply_text("🔒 <b>Для бесплатных лайков подпишись на канал(ы) ниже.</b>\n\nПосле подписки нажми «Я подписался, проверить».", reply_markup=thug_sub_kb(missing), parse_mode="HTML"); return
    await run_pending_thug(c, user_id)

async def cmd_key_new(u, c):
    uid=u.effective_user.id
    if not is_admin(uid): await u.effective_message.reply_text("Нет доступа."); return
    if not c.args or len(c.args)<3: await u.effective_message.reply_text("Использование: /key_new <user_id> <название> <кол-во> [часы]"); return
    try: target=int(c.args[0])
    except: await u.effective_message.reply_text("❌ user_id должен быть числом."); return
    name=c.args[1]; left=int(c.args[2]); hours=int(c.args[3]) if len(c.args)>=4 else 0
    add_key_to_user(target, name, left, hours); add_log(f"key_new: {uid} → {target} ({name}, {left}, {hours}h)")
    await u.effective_message.reply_text(f"✅ Ключ выдан\n👤 user_id: <code>{target}</code>\n🔑 {name}\n⚡ {left}\n⏰ {hours} ч", parse_mode="HTML")

async def cmd_keys_info(u, c):
    uid=u.effective_user.id
    if not is_admin(uid): await u.effective_message.reply_text("Нет доступа."); return
    if not c.args: await u.effective_message.reply_text("Использование: /keys_info <user_id>"); return
    try: target=int(c.args[0])
    except: await u.effective_message.reply_text("❌ user_id"); return
    entries=_active_key_entries(target)
    if not entries: await u.effective_message.reply_text(f"Нет активных ключей у <code>{target}</code>.", parse_mode="HTML"); return
    txt=f"🔑 <b>Ключи {target}</b>\n\n"
    for e in entries:
        exp = fmt_date(e["expire"]) if e.get("expire",0)>0 else "бессрочно"
        txt += f"• {e['name']} | left={e['left']} used={e.get('used',0)} | до {exp}\n"
    await u.effective_message.reply_text(txt, parse_mode="HTML")

async def cmd_status(u, c):
    apis=api_pool.get("apis",[]); avg=None; samples=[]
    for a in apis:
        s=a.get("success",0)
        if s>0 and a.get("_last_elapsed"): samples.append(a["_last_elapsed"])
    if samples: avg=sum(samples)/len(samples)
    uptime=fmt_time_left(time.time()-START_TIME); api_st="🟢 ONLINE" if not api_status.get("likes_frozen") else "🔴 OFFLINE"
    txt=(f"🤖 <b>Статус бота</b>\n\n<blockquote>🟢 Bot: <b>ONLINE</b>\n{api_st} API\n📡 API в пуле: <b>{len(apis)}</b>\n⏱ Среднее время ответа: <b>{f'{avg:.2f} сек' if avg is not None else '—'}</b>\n🕒 Uptime: <b>{uptime}</b></blockquote>")
    await u.effective_message.reply_text(txt, parse_mode="HTML")

async def cmd_admin(u: Update, c: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    if not is_admin(uid): await u.effective_message.reply_text("🚫 Нет доступа."); return
    await show_screen(u, c, f"{tg(E_ADM, '🔐')} <b>Админ-панель</b>\n\n<blockquote>Выберите раздел:</blockquote>", adm_kb())

async def cb_handler(u: Update, c: ContextTypes.DEFAULT_TYPE):
    q=u.callback_query; await q.answer(); uid=q.from_user.id; d=q.data

    if d == "noop": return
    if d == "check_sub":
        if await chk_sub(u, c):
            try: await q.message.delete()
            except: pass
            await send_main_menu(u, c)
        return
    if d == "thug_check_sub":
        if uid not in pending_thug: await q.answer("Сначала отправь /bahax UID.", show_alert=True); return
        missing=await check_thug_subscriptions(c.bot, uid)
        if missing:
            await q.answer("Подписка пока не найдена.", show_alert=True)
            try: await q.message.edit_reply_markup(reply_markup=thug_sub_kb(missing))
            except: pass
            return
        await q.answer("Подписка подтверждена ✅")
        try: await q.message.delete()
        except: pass
        await run_pending_thug(c, uid)
        return
    if d == "adm_panel":
        if not is_admin(uid): await q.answer("Нет доступа", show_alert=True); return
        await show_screen(u, c, f"{tg(E_ADM, '🔐')} <b>Админ-панель</b>\n\n<blockquote>Выберите раздел:</blockquote>", adm_kb()); return
    if d.startswith("pay_hiro_"):
        tid=d.replace("pay_hiro_",""); price=admin_settings.get("hiro_price",2)
        if price<=0: await q.answer("❌ Оплата отключена", show_alert=True); return
        try: await q.message.delete()
        except: pass
        user_states.pop(uid, None)
        try:
            await send_stars_invoice(c, uid, f"buy_{tid}", price, tid=tid)
            await c.bot.send_message(chat_id=uid, text=(f"⭐ <b>Счёт выставлен в личке!</b>\n\n<blockquote>🆔 UID: <code>{tid}</code>\n💵 К оплате: <b>{price} ⭐</b></blockquote>"), parse_mode="HTML")
        except Exception:
            try: await c.bot.send_message(chat_id=u.effective_chat.id, text=(f"❌ <b>Не удалось выставить счёт</b>\n\n<blockquote>Сначала напиши боту в личку: @{BOT_USERNAME}\nи нажми /start.</blockquote>"), parse_mode="HTML")
            except: pass
        return
    if d == "topup_confirm":
        st=user_states.get(uid, {})
        if st.get("action")!="topup_confirm": await q.answer("❌ Сессия истекла", show_alert=True); return
        amount=st.get("amount",0); total_price=st.get("price",0); user_states.pop(uid, None)
        if amount<=0 or total_price<=0: await q.answer("❌ Ошибка данных", show_alert=True); return
        try: await send_stars_invoice(c, uid, f"topup_{amount}", total_price)
        except Exception as e: await q.answer(f"❌ {e}", show_alert=True)
        return
    if d == "user_topup":
        price=admin_settings.get("hiro_price",2); bal=get_total_access(uid)
        await show_screen(u, c, f"💰 <b>Пополнение баланса</b>\n\n<blockquote>Сейчас на балансе: <b>{bal}</b> накруток\nЦена: <b>{price} ⭐</b> за штуку</blockquote>\n\nВыбери количество:", topup_kb()); return
    if d.startswith("topup_") and d != "topup_custom":
        try: amount=int(d.replace("topup_",""))
        except: await q.answer("Ошибка", show_alert=True); return
        price=admin_settings.get("hiro_price",2); total_price=amount*price
        try:
            await send_stars_invoice(c, uid, f"topup_{amount}", total_price)
            await q.answer(f"Счёт на {total_price} ⭐")
        except Exception as e: await q.answer(f"❌ {e}", show_alert=True)
        return
    if d == "topup_custom":
        user_states[uid]={"action":"wait_topup_amount"}
        await show_screen(u, c, "✏️ <b>Своё число</b>\n\nОтправь количество накруток:", cancel_kb("user_back")); return
    if d == "gift_start":
        if not gift_available(uid): await q.answer("❌ Ты уже использовал подарок", show_alert=True); return
        add_gift_balance(uid, 1); gift_claim(uid)
        await show_screen(u, c, f"🎁 <b>Подарок за старт</b>\n\n<blockquote>✅ Бот выдал тебе <b>1 бесплатную накрутку</b>!</blockquote>\n\n<b>Как использовать:</b>\n<blockquote>1️⃣ Зайди в нашу группу: {OFFICIAL_CHAT}\n2️⃣ Напиши там: <code>/like UID</code></blockquote>\n\n⚠️ <b>Работает ТОЛЬКО в этой группе!</b>", usr_kb(uid)); return

    if d == "user_groups":
        groups=user_group_list(uid)
        if not groups:
            txt=("📋 <b>Мои группы</b>\n\n<blockquote>У тебя пока нет групп.\n\n💡 <b>Как добавить:</b>\n1️⃣ Добавь бота в свою группу\n2️⃣ Сделай его админом\n3️⃣ Напиши в группе /getid\n4️⃣ Отправь ID сюда</blockquote>")
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("➕ Добавить группу", callback_data="grp_add", style="success", icon_custom_emoji_id=E_ADD)],[InlineKeyboardButton("Назад", callback_data="user_back", style="primary", icon_custom_emoji_id=E_CMD)]])
            await show_screen(u, c, txt, kb); return
        await show_screen(u, c, f"📋 <b>Мои группы</b>\n\n<blockquote>Всего: <b>{len(groups)}</b></blockquote>", groups_list_kb(uid)); return
    if d == "grp_add":
        user_states[uid]={"action":"wait_group_id"}
        await show_screen(u, c, "➕ <b>Добавить группу</b>\n\n<blockquote>1️⃣ Добавь бота в свою группу\n2️⃣ Сделай его админом\n3️⃣ Напиши в группе /getid\n4️⃣ Отправь ID сюда (например: <code>-100123456789</code>)</blockquote>", cancel_kb("user_back")); return
    if d.startswith("grp_view_"):
        gid=d.replace("grp_view_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        bal=get_group_balance(gid); name=get_group_name(gid); personal=get_total_access(uid); hist=group_history.get(str(gid),[]); used=sum(1 for h in hist if h.get("type")=="use"); bought=sum(h.get("amount",0) for h in hist if h.get("type")=="buy")
        txt=(f"📊 <b>Панель группы</b>\n\n<blockquote>🆔 ID: <code>{gid}</code>\n⚙️ Название: <b>{name}</b>\n\n💰 Баланс группы: <b>{bal}</b> накруток\n👤 Твой личный баланс: <b>{personal}</b>\n📅 Куплено: <b>{bought}</b>\n⚡ Использовано: <b>{used}</b></blockquote>")
        await show_screen(u, c, txt, group_panel_kb(gid)); return
    if d.startswith("grp_buy_"):
        gid=d.replace("grp_buy_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        user_states[uid]={"action":"wait_group_buy_amount","gid":gid}
        await show_screen(u, c, f"💰 <b>Купить накрутки для группы</b>\n\n<blockquote>Группа: <code>{gid}</code>\nЦена: <b>{admin_settings.get('group_price',2)} ⭐</b> за накрутку</blockquote>\n\nСколько накруток купить?", cancel_kb(f"grp_view_{gid}")); return
    if d.startswith("grp_pay_"):
        parts=d.replace("grp_pay_","").split("_"); gid=parts[0]; amount=int(parts[1])
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        price=admin_settings.get("group_price",2); total_price=amount*price
        try: await send_stars_invoice(c, uid, f"group_{gid}_{amount}", total_price, gid=gid, amount=amount)
        except Exception as e: await q.answer(f"❌ {e}", show_alert=True)
        return
    if d.startswith("grp_transfer_in_"):
        gid=d.replace("grp_transfer_in_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        personal=get_total_access(uid)
        if personal<=0: await q.answer("❌ У тебя нет накруток на личном балансе", show_alert=True); return
        user_states[uid]={"action":"wait_transfer_in_amount","gid":gid}
        await show_screen(u, c, f"📥 <b>Перелить с личного на группу</b>\n\n<blockquote>Твой личный баланс: <b>{personal}</b> накруток</blockquote>\n\nСколько перелить?", cancel_kb(f"grp_view_{gid}")); return
    if d.startswith("grp_transfer_out_"):
        gid=d.replace("grp_transfer_out_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        bal=get_group_balance(gid)
        if bal<=0: await q.answer("❌ Баланс группы пуст", show_alert=True); return
        user_states[uid]={"action":"wait_transfer_out_amount","gid":gid}
        await show_screen(u, c, f"📤 <b>Вывести с группы на личный</b>\n\n<blockquote>Баланс группы: <b>{bal}</b> накруток</blockquote>\n\nСколько вывести?", cancel_kb(f"grp_view_{gid}")); return
    if d.startswith("grp_setname_"):
        gid=d.replace("grp_setname_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        user_states[uid]={"action":"wait_group_name","gid":gid}
        await show_screen(u, c, f"⚙️ <b>Настроить название</b>\n\n<blockquote>Сейчас: <b>{get_group_name(gid)}</b>\n\nОтправь новое название:\n(макс {GROUP_NAME_MAX} символов, можно эмодзи, без HTML)</blockquote>", cancel_kb(f"grp_view_{gid}")); return
    if d.startswith("grp_hist_"):
        gid=d.replace("grp_hist_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        hist=group_history.get(str(gid),[])
        if not hist: txt="📜 <b>История группы</b>\n\n<blockquote>Пока пусто.</blockquote>"
        else:
            txt="📜 <b>История группы</b>\n\n<blockquote>"
            for h in hist[:20]: txt+=f"🕐 {h['date']} — {'➕ Куплено' if h.get('type')=='buy' else '⚡ Использовано'} {h.get('amount','')} {h.get('info','')}\n"
            txt+="</blockquote>"
        await show_screen(u, c, txt, group_panel_kb(gid)); return
    if d.startswith("grp_del_confirm_"):
        gid=d.replace("grp_del_confirm_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        bal=get_group_balance(gid)
        if bal>0: add_paid_balance(uid, bal)
        for dict_obj, file_obj in [(group_buyers,GBMF),(group_balances,GBF),(group_names,GNAMEF),(group_history,GHISTF)]:
            if str(gid) in dict_obj: del dict_obj[str(gid)]; sj(file_obj, dict_obj)
        add_log(f"Группа удалена: {gid} владельцем {uid}")
        await show_screen(u, c, f"✅ <b>Группа удалена</b>\n\n<blockquote>💰 Возвращено на баланс: <b>{bal}</b> накруток\n📊 Твой баланс: <b>{get_total_access(uid)}</b></blockquote>", usr_kb(uid)); return
    if d.startswith("grp_del_"):
        gid=d.replace("grp_del_","")
        if str(gid) not in group_buyers or str(group_buyers.get(gid))!=str(uid): await q.answer("❌ Нет доступа", show_alert=True); return
        bal=get_group_balance(gid)
        await show_screen(u, c, f"⚠️ <b>Удалить группу?</b>\n\n<blockquote>Группа: <code>{gid}</code>\nОстаток баланса: <b>{bal}</b> накруток\n\nОни вернутся на твой личный баланс.</blockquote>", group_delete_confirm_kb(gid)); return
    if d == "dice_menu":
        bal=dice_balance(uid); can=dice_can_roll(uid); status="🎲 Готов к броску!" if can else f"⏰ Следующий бросок через <b>{fmt_time_left(dice_time_left(uid))}</b>"
        await show_screen(u, c, f"🎲 <b>Кубик удачи</b>\n\n<blockquote>🎯 <b>Правила:</b>\n• Выпадет 6 → получаешь <b>1 игровую накрутку</b>\n• 1 бросок раз в 24 часа\n• Накрутка сгорает через 24 часа</blockquote>\n\n📊 <b>Статус:</b> {status}" + (f"\n\n🎁 На балансе: {bal} накруток" if bal>0 else ""), dice_menu_kb(uid)); return
    if d == "dice_roll":
        if not dice_can_roll(uid): await q.answer(f"⏰ Следующий бросок через {fmt_time_left(dice_time_left(uid))}", show_alert=True); return
        try: await q.message.delete()
        except: pass
        old=menu_messages.get(uid)
        if old:
            try: await c.bot.delete_message(chat_id=uid, message_id=old)
            except: pass
        dice_msg=await c.bot.send_dice(chat_id=uid, emoji="🎲"); u_d=get_dice_data(uid); u_d["last_roll"]=time.time(); u_d["total_rolls"]=u_d.get("total_rolls",0)+1; sj(DGF, dice_game)
        await asyncio.sleep(4); value=dice_msg.dice.value
        if value==6:
            dice_add_balance(uid, DICE_REWARD); bal=dice_balance(uid)
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("Использовать накрутку", callback_data="dice_use", style="success", icon_custom_emoji_id=E_ADD)],[InlineKeyboardButton("В меню", callback_data="user_back", style="primary")]])
            await c.bot.send_message(chat_id=uid, text=(f"🎉 <b>ПОБЕДА!</b>\n\n🎲 Выпало: <b>6</b>\n\n<blockquote>🎁 Начислена <b>{DICE_REWARD} игровая накрутка</b>!\n⚡ На балансе: <b>{bal}</b></blockquote>"), reply_markup=kb, parse_mode="HTML")
        else:
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("В меню", callback_data="user_back", style="primary")]])
            await c.bot.send_message(chat_id=uid, text=(f"😔 <b>Не повезло</b>\n\n🎲 Выпало: <b>{value}</b>\n\n<blockquote>Попробуй снова через 24 часа!</blockquote>"), reply_markup=kb, parse_mode="HTML")
        return
    if d == "dice_use":
        bal=dice_balance(uid)
        if bal<=0: await q.answer("❌ У тебя нет игровых накруток", show_alert=True); return
        user_states[uid]={"action":"wait_dice_uid"}
        await show_screen(u, c, f"🎲 <b>Использование игровой накрутки</b>\n\n<blockquote>⚡ На балансе: <b>{bal}</b>\n\n📝 Отправь UID игрока:</blockquote>\n\n💡 <b>Пример:</b> <code>123456789</code>", cancel_kb("user_back")); return
    if d == "user_key_input":
        user_states[uid]={"action":"wait_key"}
        await show_screen(u, c, f"{tg(E_KEY,'🔑')} <b>Активация ключа</b>\n\n<blockquote>1️⃣ Скопируйте название ключа\n2️⃣ Отправьте его одним сообщением\n3️⃣ Бот проверит и активирует</blockquote>\n\n💡 <b>Пример:</b> <code>BAHA-50</code>", cancel_kb("user_back")); return
    if d == "user_key_panel":
        entries=_active_key_entries(uid)
        if not entries: await show_screen(u, c, "❌ Ключ не активирован.", usr_kb(uid)); return
        txt=f"{tg(E_KEY,'🔑')} <b>Premium-панель</b>\n\n"
        for e in entries:
            exp = fmt_date(e["expire"]) if e.get("expire",0)>0 else "бессрочно"
            txt+=f"<blockquote>🔑 <code>{e['name']}</code>\n⚡ Осталось: <b>{e['left']}</b>\n✅ Использовано: <b>{e.get('used',0)}</b>\n⏰ До: <b>{exp}</b></blockquote>\n"
        await show_screen(u, c, txt, key_panel_kb()); return
    if d == "key_use":
        if not has_key(uid): await show_screen(u, c, "❌ Ключ не активен.", usr_kb(uid)); return
        user_states[uid]={"action":"wait_key_uid"}
        await show_screen(u, c, "🚀 <b>Использование ключа</b>\n\n<blockquote>Отправь UID игрока:</blockquote>\n\n💡 <b>Пример:</b> <code>123456789</code>", cancel_kb("user_back")); return
    if d == "key_stat":
        if not has_key(uid): await show_screen(u, c, "❌ Ключ не активирован.", usr_kb(uid)); return
        entries=_active_key_entries(uid); txt="📊 <b>Статистика ключей</b>\n\n"
        for e in entries:
            exp=fmt_date(e["expire"]) if e.get("expire",0)>0 else "бессрочно"
            txt+=f"<blockquote>🔑 <code>{e['name']}</code>\n⚡ Осталось: <b>{e['left']}</b>\n✅ Использовано: <b>{e.get('used',0)}</b>\n⏰ До: <b>{exp}</b></blockquote>\n"
        await show_screen(u, c, txt, key_panel_kb()); return
    if d == "key_hist": await show_screen(u, c, get_hist(uid), key_panel_kb()); return
    if d == "user_promo":
        if has_promo(uid):
            p=promo_activations[str(uid)]; et=p.get("expire",0); tl=int(et-time.time()) if et>0 else 0
            await show_screen(u, c, f"{tg(E_PRM,'🎟')} <b>Мой промокод</b>\n\n<blockquote>🎟 Код: <code>{p.get('code','')}</code>\n⚡ Осталось: <b>{p.get('left',0)}</b>\n✅ Использовано: <b>{p.get('used',0)}</b>\n⏰ До: <b>{fmt_date(et) if et>0 else '—'}</b>\n🕐 Осталось: <b>{max(0,tl//3600)} ч</b></blockquote>", promo_panel_kb()); return
        if user_has_any_promo(uid): await show_screen(u, c, "🎟 <b>Промокод</b>\n\n❌ Уже активирован ранее.", usr_kb(uid)); return
        user_states[uid]={"action":"wait_promo"}
        await show_screen(u, c, f"{tg(E_PRM,'🎟')} <b>Активация промокода</b>\n\n<blockquote>Отправь промокод одним сообщением.</blockquote>\n\n💡 <b>Пример:</b> <code>BAHA2025</code>", cancel_kb("user_back")); return
    if d == "promo_use":
        if not has_promo(uid): await show_screen(u, c, "❌ Промокод не активен.", usr_kb(uid)); return
        user_states[uid]={"action":"wait_promo_uid"}
        await show_screen(u, c, "🚀 <b>Использование промокода</b>\n\n<blockquote>Отправь UID игрока:</blockquote>", cancel_kb("user_back")); return
    if d == "promo_stat":
        if not has_promo(uid): await show_screen(u, c, "❌ Промокод не активен.", usr_kb(uid)); return
        p=promo_activations[str(uid)]; et=p.get("expire",0)
        await show_screen(u, c, f"📊 <b>Статистика промокода</b>\n\n<blockquote>🎟 <code>{p.get('code','')}</code>\n⚡ Осталось: <b>{p.get('left',0)}</b>\n✅ Использовано: <b>{p.get('used',0)}</b>\n⏰ До: <b>{fmt_date(et) if et>0 else '—'}</b></blockquote>", promo_panel_kb()); return
    if d == "user_status":
        parts=[]
        if has_key(uid):
            entries=_active_key_entries(uid); exp=get_key_expire_min(uid)
            parts.append(f"⭐ Premium · ключей: {len(entries)} · до {fmt_date(exp) if exp>0 else '∞'}")
        if has_promo(uid):
            p=promo_activations[str(uid)]; parts.append(f"🎟 Промокод <code>{p.get('code','')}</code>: <b>{p.get('left',0)}</b>")
        if dice_balance(uid)>0: parts.append(f"🎲 Игровые: <b>{dice_balance(uid)}</b>")
        if get_paid_balance(uid)>0: parts.append(f"💰 Оплаченных: <b>{get_paid_balance(uid)}</b>")
        if get_gift_balance(uid)>0: parts.append(f"🎁 Подарочных: <b>{get_gift_balance(uid)}</b>")
        groups=user_group_list(uid)
        if groups: parts.append(f"👥 Групп: <b>{len(groups)}</b>")
        access="\n".join(parts) if parts else "❌ Нет активного доступа"; un=u.effective_user.username or u.effective_user.first_name
        txt=(f"{tg(E_ST,'📊')} <b>Статус</b>\n\n{tg(E_USR,'👤')} <b>Профиль</b>\n<blockquote>🆔 ID: <code>{uid}</code>\n📛 @{un}</blockquote>\n\n{tg(E_KEY,'🔑')} <b>Доступ:</b>\n<blockquote>{access}</blockquote>")
        await show_screen(u, c, txt, InlineKeyboardMarkup([[InlineKeyboardButton("Назад", callback_data="user_back", style="primary")]])); return
    if d == "user_ref":
        uid_s=str(uid); refs=lj(RF,{})
        if uid_s not in refs: refs[uid_s]={"clicks":0,"active":0}; sj(RF, refs)
        cl=refs[uid_s].get("clicks",0); ac=refs[uid_s].get("active",0); link=f"https://t.me/{BOT_USERNAME}?start=ref_{uid}"
        def prog(cur, tot):
            f=min(int((cur % tot)/tot*20),20); return f"[{'█'*f}{'░'*(20-f)}] {int((cur % tot)/tot*100)}%"
        txt=(f"{tg(E_REF,'🔗')} <b>Реферальная ссылка</b>\n\n<code>{link}</code>\n\n📊 Переходов: <b>{cl}</b> | Активных: <b>{ac}</b>\n\n🔗 <b>Старты</b>\n<blockquote>{prog(cl,REF_CLK)}\n✅ {cl % REF_CLK}/{REF_CLK}</blockquote>\n\n✅ <b>Активные</b>\n<blockquote>{prog(ac,REF_REG)}\n✅ {ac % REF_REG}/{REF_REG}</blockquote>\n\n💡 За {REF_CLK} стартов — <b>+{REF_CLK_REWARD} накрутка</b>\nЗа {REF_REG} регистраций — <b>+{REF_REG_REWARD} накрутки</b>\n\n👉 {BUY_LINK}")
        await show_screen(u, c, txt, InlineKeyboardMarkup([[InlineKeyboardButton("Назад", callback_data="user_back", style="primary")]]), disable_preview=True); return
    if d == "user_back": await send_main_menu(u, c); return
    if d == "user_me": await cmd_me(u, c); return
    if d == "user_ticket":
        user_states[uid]={"action":"wait_ticket"}
        await show_screen(u, c, f"{tg(E_TKT,'🎫')} <b>Поддержка</b>\n\n<blockquote>Опишите вашу проблему одним сообщением.\nСообщение уйдёт админу только после подтверждения.</blockquote>", cancel_kb("user_back")); return

    if not is_admin(uid): return

    if d == "adm_set_test_uid":
        admin_state[uid] = {"action": "wait_test_uid"}
        current = admin_settings.get("test_uid", "14556644333")
        await show_screen(u, c, f"⚙️ <b>Тестовый ID</b>\n\nСейчас: <code>{current}</code>\n\nОтправь новый ID (только цифры):", adm_back()); return
    if d.startswith("tkt_reply_"):
        tid=d.replace("tkt_reply_","")
        if tid not in tickets: await q.answer("Тикет не найден", show_alert=True); return
        admin_ticket_reply[uid]=tid; admin_state[uid]={"action":"wait_ticket_reply"}
        await show_screen(u, c, f"✏️ <b>Ответ на обращение</b>\n\nОтправь сообщение пользователю:", adm_back()); return
    if d == "adm_thug_free_tgl":
        admin_settings["thug_free_enabled"]=not admin_settings.get("thug_free_enabled", False); sj(AF2, admin_settings)
        st="ВКЛЮЧЕНЫ ✅" if admin_settings["thug_free_enabled"] else "ВЫКЛЮЧЕНЫ ⛔"
        await show_screen(u, c, f"🎁 <b>Бесплатные лайки /bahax</b>\n\nСтатус: <b>{st}</b>\n\nКоманда: <code>/bahax UID</code>", adm_kb()); return
    if d == "adm_thug_channels":
        channels=admin_settings.get("thug_channels",[]) or []
        listing="\n".join(f"• <code>{ch}</code>" for ch in channels) if channels else "Пока каналы не добавлены."
        rows=[[InlineKeyboardButton("➕ Добавить канал", callback_data="adm_thug_addch", style="success")]]
        rows+=[ [InlineKeyboardButton(f"❌ Удалить {ch}", callback_data=f"adm_thug_delch_{i}", style="danger")] for i, ch in enumerate(channels)]
        rows.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, f"🔒 <b>Подписки только для /bahax</b>\n\n{listing}\n\nОни проверяются только для команды /bahax.", InlineKeyboardMarkup(rows)); return
    if d == "adm_thug_addch":
        admin_state[uid]={"action":"wait_thug_channel"}
        await show_screen(u, c, "➕ <b>Добавление канала для /bahax</b>\n\nОтправь @username канала или ссылку https://t.me/username.\nБот должен быть администратором канала."); return
    if d.startswith("adm_thug_delch_"):
        try:
            index=int(d.rsplit("_",1)[1]); channels=admin_settings.get("thug_channels",[]); removed=channels.pop(index); admin_settings["thug_channels"]=channels; sj(AF2, admin_settings); await q.answer(f"Удалён: {removed}")
        except Exception: await q.answer("Не удалось удалить.", show_alert=True)
        channels=admin_settings.get("thug_channels",[]) or []
        listing="\n".join(f"• <code>{ch}</code>" for ch in channels) if channels else "Пока каналы не добавлены."
        rows=[[InlineKeyboardButton("➕ Добавить канал", callback_data="adm_thug_addch", style="success")]]
        rows+=[ [InlineKeyboardButton(f"❌ Удалить {ch}", callback_data=f"adm_thug_delch_{i}", style="danger")] for i, ch in enumerate(channels)]
        rows.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, f"🔒 <b>Подписки для /bahax</b>\n\n{listing}", InlineKeyboardMarkup(rows)); return
    if d == "adm_admins":
        rows=[]
        for a in sorted(ADMIN_IDS):
            mark="👑 " if a==OWNER_ID else "• "; rows.append([InlineKeyboardButton(f"{mark}{a}", callback_data=f"adm_admin_view_{a}", style="primary")])
        rows.append([InlineKeyboardButton("➕ Добавить", callback_data="adm_admin_add", style="success", icon_custom_emoji_id=E_ADD)])
        rows.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, f"👑 <b>Администраторы</b>\n\n<blockquote>Всего: {len(ADMIN_IDS)}</blockquote>", InlineKeyboardMarkup(rows)); return
    if d == "adm_admin_add":
        if not is_owner(uid): await q.answer("Только владелец может добавлять админов", show_alert=True); return
        admin_state[uid]={"action":"wait_admin_add"}
        await show_screen(u, c, "➕ Отправь Telegram ID нового админа:", adm_back()); return
    if d.startswith("adm_admin_view_"):
        try: target=int(d.replace("adm_admin_view_",""))
        except: return
        can_del = is_owner(uid) and target!=OWNER_ID and len(ADMIN_IDS)>1
        kb=[[InlineKeyboardButton("❌ Удалить", callback_data=f"adm_admin_del_{target}", style="danger")]] if can_del else []
        kb.append([InlineKeyboardButton("Назад", callback_data="adm_admins", style="primary")])
        await show_screen(u, c, f"👤 <b>Админ</b>\n\n<blockquote>ID: <code>{target}</code>\nРоль: {'👑 OWNER' if target==OWNER_ID else 'admin'}</blockquote>", InlineKeyboardMarkup(kb)); return
    if d.startswith("adm_admin_del_"):
        try: target=int(d.replace("adm_admin_del_",""))
        except: return
        if not is_owner(uid): await q.answer("Только владелец", show_alert=True); return
        ok, msg = remove_admin(target); await q.answer(msg, show_alert=True)
        if ok: await show_screen(u, c, f"✅ {msg}", adm_kb())
        return
    if d == "adm_notify_tgl":
        admin_settings["notify_chats"]=not admin_settings.get("notify_chats", True); sj(AF2, admin_settings)
        await show_screen(u, c, f"{tg(E_ADM,'🔐')} <b>Админ-панель</b>\n\n🔔 Уведомления: <b>{'ВКЛ ✅' if admin_settings['notify_chats'] else 'ВЫКЛ 🔕'}</b>", adm_kb()); return
    if d == "adm_back":
        await show_screen(u, c, f"{tg(E_ADM,'🔐')} <b>Админ-панель</b>\n\n<blockquote>Выберите раздел:</blockquote>", adm_kb()); return
    if d == "adm_hiro_price":
        admin_state[uid]={"action":"wait_hiro_price"}
        await show_screen(u, c, f"⭐ <b>Цена /like</b>\n\nСейчас: <b>{admin_settings.get('hiro_price',2)} ⭐</b>\n\nОтправь новую цену:", adm_back()); return
    if d == "adm_group_price":
        admin_state[uid]={"action":"wait_group_price"}
        await show_screen(u, c, f"💰 <b>Цена для групп</b>\n\nСейчас: <b>{admin_settings.get('group_price',2)} ⭐</b>\n\nОтправь новую цену:", adm_back()); return
    if d == "adm_set_photo":
        admin_state[uid]={"action":"wait_menu_photo"}
        await show_screen(u, c, "🖼 <b>Фото главного меню</b>\n\nОтправь фото одним сообщением.", adm_back()); return
    if d == "adm_set_hiro_photo":
        admin_state[uid]={"action":"wait_hiro_photo"}
        await show_screen(u, c, "🖼 <b>Медиа успешной накрутки</b>\n\nОтправь фото или GIF.", adm_back()); return
    if d == "adm_set_hiro_error_photo":
        admin_state[uid]={"action":"wait_hiro_error_photo"}
        await show_screen(u, c, "⚠️ <b>Медиа при 0 лайков</b>\n\nОтправь отдельное фото или GIF.", adm_back()); return
    if d == "adm_api_manager":
        apis=api_pool.get("apis", [])
        txt="🔧 <b>API менеджер</b>\n\n" + f"<blockquote>Текущий: <b>{(apis[api_pool['current']]['name'] if apis else '—')}</b>\nПорог ротации: <b>{api_pool.get('threshold', API_ROTATION_DEFAULT)}</b> запросов\nВсего в пуле: <b>{len(apis)}</b> · Активных: <b>{len(_enabled_apis())}</b></blockquote>\n\n"
        for i, a in enumerate(apis):
            if i == api_pool["current"]:
                mark = "🟢" # Активен
            elif a.get("requests", 0) >= api_pool.get("threshold", API_ROTATION_DEFAULT):
                mark = "🔴" # Отработал
            else:
                mark = "🔵" # В ожидании
            reqs=a.get("requests",0); left=max(0, api_pool.get("threshold", API_ROTATION_DEFAULT)-reqs)
            txt+=f"{mark} <b>{a.get('name')}</b> ({a.get('type','sub')})\n<blockquote>req={reqs} · до switch={left} · ✅{a.get('success',0)} · 0️⃣{a.get('zero',0)} · ❌{a.get('errors',0)}</blockquote>\n"
        rows=[[InlineKeyboardButton("➕ Добавить API", callback_data="adm_api_add", style="success", icon_custom_emoji_id=E_ADD)]]
        rows.append([InlineKeyboardButton("🔄 Порог ротации", callback_data="adm_api_threshold", style="primary")])
        for i, a in enumerate(apis):
            if i == api_pool["current"]:
                btn_style = "success" # Зеленая
            elif a.get("requests", 0) >= api_pool.get("threshold", API_ROTATION_DEFAULT):
                btn_style = "danger" # Красная
            else:
                btn_style = "primary" # Синяя
            rows.append([InlineKeyboardButton(f"{a.get('name')}", callback_data=f"adm_api_switch_{i}", style=btn_style)])
        rows.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, txt, InlineKeyboardMarkup(rows)); return
    if d.startswith("adm_api_switch_"):
        try: idx = int(d.replace("adm_api_switch_", ""))
        except: return
        if 0 <= idx < len(api_pool["apis"]):
            api_pool["current"] = idx
            api_pool["apis"][idx]["requests"] = 0 # Сбрасываем счетчик
            save_api_pool()
            await q.answer(f"✅ Переключено на {api_pool['apis'][idx]['name']}", show_alert=True)
            # Перерисовываем меню
            d = "adm_api_manager" # Трюк, чтобы вызвать отрисовку ниже
            await cb_handler(u, c) # Рекурсивный вызов (осторожно, но для меню ок)
        return
    if d == "adm_api_add":
        admin_state[uid] = {"action": "adm_api_auto_name"}
        await show_screen(u, c, "🔧 <b>Добавление API</b>\n\n<b>Шаг 1/3</b>\nОтправь название для этого API (например, <code>API-1</code>):", adm_back()); return
    if d == "adm_api_threshold":
        admin_state[uid]={"action":"wait_api_threshold"}
        await show_screen(u, c, f"🔄 <b>Порог ротации</b>\n\nСейчас: <b>{api_pool.get('threshold', API_ROTATION_DEFAULT)}</b>\n\nОтправь новое число:", adm_back()); return
    if d.startswith("adm_api_ren_"):
        try: idx=int(d.replace("adm_api_ren_",""))
        except: return
        apis=api_pool.get("apis", [])
        if idx<0 or idx>=len(apis): return
        admin_state[uid]={"action":"adm_api_rename","idx":idx}
        await show_screen(u, c, f"✏️ Новое название для <b>{apis[idx].get('name')}</b>:", adm_back()); return
    if d.startswith("adm_api_tgl_"):
        try: idx=int(d.replace("adm_api_tgl_",""))
        except: return
        apis=api_pool.get("apis", [])
        if 0<=idx<len(apis):
            apis[idx]["enabled"]=not apis[idx].get("enabled", True); save_api_pool(); await q.answer("OK")
            await show_screen(u, c, "🔧 Обновлено.", adm_back())
        return
    if d == "adm_groups": await show_adm_groups_page(u, c, 0); return
    if d.startswith("adm_grp_pg_"): await show_adm_groups_page(u, c, int(d.replace("adm_grp_pg_",""))); return
    if d.startswith("adm_grp_view_"):
        gid=d.replace("adm_grp_view_","")
        if str(gid) not in group_buyers: await show_screen(u, c, "❌ Группа не найдена.", adm_back()); return
        owner=group_buyers.get(gid); bal=get_group_balance(gid); name=get_group_name(gid)
        owner_un=phones.get(str(owner),{}).get("username","")
        owner_link=f'<a href="https://t.me/@id{owner}">@{owner_un}</a>' if owner_un else f'<a href="https://t.me/@id{owner}">{owner}</a>'
        hist=group_history.get(str(gid),[]); used=sum(1 for h in hist if h.get("type")=="use"); bought=sum(h.get("amount",0) for h in hist if h.get("type")=="buy")
        txt=(f"📊 <b>Группа</b>\n\n<blockquote>🆔 ID: <code>{gid}</code>\n👤 Владелец: {owner_link}\n⚙️ Название: <b>{name}</b>\n\n💰 Баланс: <b>{bal}</b>\n📅 Куплено: <b>{bought}</b>\n⚡ Использовано: <b>{used}</b></blockquote>")
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("➕ Начислить 10", callback_data=f"adm_grp_add10_{gid}", style="success", icon_custom_emoji_id=E_ADD)],[InlineKeyboardButton("🗑 Удалить", callback_data=f"adm_grp_del_{gid}", style="danger", icon_custom_emoji_id=E_ERR)],[InlineKeyboardButton("◀️ К списку", callback_data="adm_groups", style="primary")]])
        await show_screen(u, c, txt, kb); return
    if d.startswith("adm_grp_add10_"):
        gid=d.replace("adm_grp_add10_",""); add_group_balance(gid, 10); add_group_hist(gid,"buy",10,"Админ начислил")
        await q.answer("✅ +10 накруток", show_alert=True); return
    if d.startswith("adm_grp_del_"):
        gid=d.replace("adm_grp_del_","")
        for dict_obj, file_obj in [(group_buyers,GBMF),(group_balances,GBF),(group_names,GNAMEF),(group_history,GHISTF)]:
            if str(gid) in dict_obj: del dict_obj[str(gid)]; sj(file_obj, dict_obj)
        await q.answer("🗑 Удалена", show_alert=True); await show_adm_groups_page(u, c, 0); return
    if d == "adm_chats":
        chat_list=get_chat_list()
        if not chat_list: await show_screen(u, c, "💬 <b>Чаты юзеров</b>\n\n<blockquote>Пока никто не писал.</blockquote>", adm_back()); return
        b=[]
        for uu in chat_list[:50]:
            ph=phones.get(uu,{}); un=ph.get("username","") or ph.get("name","") or uu; unread=get_unread(uu)
            b.append([InlineKeyboardButton(f"👤 {un}{f' 🔴 {unread}' if unread>0 else ''}", callback_data=f"chat_{uu}", style="primary" if unread==0 else "success")])
        b.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, f"💬 <b>Чаты юзеров</b>\n\n📦 Всего: <b>{len(chat_list)}</b>\n🔴 Новых: <b>{sum(get_unread(x) for x in chat_list)}</b>", InlineKeyboardMarkup(b)); return
    if d.startswith("chat_hist_"):
        target=d.replace("chat_hist_",""); await show_screen(u, c, get_hist(target), chat_user_kb(target)); return
    if d.startswith("chat_acc_"):
        target=d.replace("chat_acc_","")
        txt=f"💎 <b>Доступ</b> <code>{target}</code>\n\n🔑 Ключей: <b>{len(_active_key_entries(target))}</b>\n🎟 Промокод: <b>{'да' if has_promo(target) else 'нет'}</b>\n\n💰 Оплаченных: {get_paid_balance(target)}\n🎁 Подарочных: {get_gift_balance(target)}"
        await show_screen(u, c, txt, chat_user_kb(target)); return
    if d.startswith("chat_view_"):
        target=d.replace("chat_view_",""); mark_chat_read(target)
        data=chat_messages.get(target,{}); msgs=data.get("messages",[]) if isinstance(data, dict) else data
        if not msgs: await show_screen(u, c, f"💬 <b>Переписка с</b> <code>{target}</code>\n\n<blockquote>Пусто.</blockquote>", chat_user_kb(target)); return
        txt=f"💬 <b>Переписка с</b> <code>{target}</code>\n\n"
        for m in msgs[:25]: txt+=f"{'👤' if m['from']=='user' else '🔐'} <b>{m['date']}</b>\n{m['text']}\n\n"
        await show_screen(u, c, txt, chat_user_kb(target)); return
    if d.startswith("chat_reply_"):
        target=d.replace("chat_reply_",""); admin_chat_reply[uid]=target; admin_state[uid]={"action":"wait_chat_reply"}
        await show_screen(u, c, f"✏️ <b>Написать юзеру</b> <code>{target}</code>\n\nОтправь текст:", chat_user_kb(target)); return
    if d.startswith("chat_"):
        target=d.replace("chat_",""); ph=phones.get(target,{})
        if not ph: await show_screen(u, c, "❌ Юзер не найден.", adm_back()); return
        txt=(f"👤 <b>Карточка</b>\n\n🆔 <code>{target}</code>\n📛 {ph.get('name','—')}\n🔗 @{ph.get('username','—')}\n📱 <code>{ph.get('phone','—')}</code>\n📅 {ph.get('date','—')}\n\n🔴 Непрочитанных: <b>{get_unread(target)}</b>")
        await show_screen(u, c, txt, chat_user_kb(target)); return
    if d == "adm_keys":
        b=[[InlineKeyboardButton("Создать ключ", callback_data="key_new", style="success", icon_custom_emoji_id=E_ADD)]]; items=[]
        for u_k, wrapper in keys.items():
            if not isinstance(wrapper, dict): continue
            for e in wrapper.get("keys", []): items.append((u_k, e))
        items.sort(key=lambda x: x[1].get("activated",0), reverse=True)
        for u_k, e in items[:30]:
            un=phones.get(u_k,{}).get("username","?"); b.append([InlineKeyboardButton(f"👤 {un} | {e.get('name')} | {e.get('left')}", callback_data=f"adm_key_{u_k}", style="primary")])
        b.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, f"🔑 <b>Ключи</b>\n\n📦 Записей: <b>{len(items)}</b>", InlineKeyboardMarkup(b)); return
    if d == "key_new":
        admin_state[uid]={"action":"key_new_name"}
        await show_screen(u, c, f"{tg(E_KEY,'🔑')} <b>Создание ключа</b>\n\n📝 <b>Шаг 1/3</b> — Название\n\nОтправь название:\n<blockquote>💡 Пример: <code>BAHA-50</code></blockquote>", adm_back()); return
    if d.startswith("adm_key_"):
        t=d.replace("adm_key_","")
        if t in keys:
            entries=_active_key_entries(t); txt=f"👤 <b>Владелец</b>\n<blockquote>🆔 <code>{t}</code>\n📛 @{phones.get(t,{}).get('username','?')}</blockquote>\n\n"
            for e in entries:
                exp=fmt_date(e["expire"]) if e.get("expire",0)>0 else "бессрочно"
                txt+=f"🔑 <code>{e['name']}</code> | left={e['left']} | used={e.get('used',0)} | до {exp}\n"
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("+10", callback_data=f"key_add_10_{t}", style="success", icon_custom_emoji_id=E_ADD), InlineKeyboardButton("+50", callback_data=f"key_add_50_{t}", style="success", icon_custom_emoji_id=E_ADD)],[InlineKeyboardButton("Удалить", callback_data=f"key_del_{t}", style="danger", icon_custom_emoji_id=E_ERR)],[InlineKeyboardButton("Назад", callback_data="adm_keys", style="primary")]])
            await show_screen(u, c, txt, kb)
        return
    if d.startswith("key_add_"):
        parts=d.split("_")
        try: cnt=int(parts[2]); t=parts[3]
        except: return
        if t in keys:
            for e in keys[t].get("keys", []): e["left"]=e.get("left",0)+cnt; break
            sj(KEYSF, keys)
        await q.answer(f"✅ +{cnt}"); return
    if d.startswith("key_del_"):
        t=d.replace("key_del_","")
        if t in keys: del keys[t]; sj(KEYSF, keys)
        await show_screen(u, c, "🗑 Удалён.", adm_back()); return
    if d == "adm_phones": await show_phones_page(u, c, 0); return
    if d.startswith("adm_ph_pg_"): await show_phones_page(u, c, int(d.replace("adm_ph_pg_",""))); return
    if d.startswith("adm_user_"): await show_user_card(u, c, d.replace("adm_user_","")); return
    if d == "adm_ph_search":
        admin_state[uid]={"action":"wait_search"}
        await show_screen(u, c, "🔍 <b>Поиск</b>\n\nОтправь ID / @username / номер / имя:"); return
    if d == "adm_stats":
        await show_screen(u, c, f"📊 <b>Общая статистика</b>\n\n<blockquote>👥 Юзеров: <b>{len(phones)}</b>\n🔑 Ключей: <b>{len(keys)}</b>\n🎟 Промокодов: <b>{len(promo_activations)}</b>\n💬 Диалогов: <b>{len(get_chat_list())}</b>\n🎁 Подарков: <b>{len(gift_claimed)}</b>\n🔄 Авто-лайк: <b>{len(autolike.get('db',{}))}/{MAX_AUTOLIKE}</b>\n👥 Групп: <b>{len(group_buyers)}</b>\n💰 Баланс групп: <b>{sum(group_balances.values())}</b></blockquote>", adm_back()); return
    if d == "adm_logs":
        if not logs: await show_screen(u, c, "📋 Логов нет.", adm_back()); return
        txt="📋 <b>Логи</b>\n\n<blockquote>"
        for l in logs[:25]: txt+=f"🕐 {l['date']}\n   {l['t']}\n"
        await show_screen(u, c, txt+"</blockquote>", adm_back()); return
    if d == "adm_bc":
        admin_state[uid]={"action":"wait_bc"}
        await show_screen(u, c, "📢 <b>Рассылка</b>\n\n<blockquote>Отправь фото или текст.</blockquote>\n\n⚠️ Будет предпросмотр!"); return
    if d == "bc_send":
        data=bc_temp.get(uid)
        if not data:
            try: await q.edit_message_text("❌ Данные потеряны.")
            except: pass
            return
        try: await q.edit_message_text("📢 <b>Рассылка...</b>", parse_mode="HTML")
        except: pass
        total, sent, blocked, failed = await do_broadcast(c, data.get("kind"), data.get("photo_id"), data.get("caption"), data.get("text"))
        bc_temp.pop(uid, None); add_log(f"Рассылка: {sent}/{total}, blocked {blocked}, failed {failed}")
        await show_screen(u, c, f"✅ <b>Рассылка</b>\n\n<blockquote>📦 Всего: {total}\n✅ Отправлено: {sent}\n❌ Блок: {blocked}\n⚠️ Ошибок: {failed}</blockquote>", adm_back()); return
    if d == "bc_cancel":
        bc_temp.pop(uid, None); admin_state.pop(uid, None)
        await show_screen(u, c, "❌ Отменено.", adm_back()); return
    if d == "adm_api":
        st="🟢 РАБОТАЕТ" if not api_status.get("likes_frozen") else "🔴 ЗАМОРОЖЕН"
        await show_screen(u, c, f"🔧 <b>API</b>: {st}", InlineKeyboardMarkup([[InlineKeyboardButton("Заморозить" if not api_status.get("likes_frozen") else "Разморозить", callback_data="adm_api_tgl", style="danger" if not api_status.get("likes_frozen") else "success")],[InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")]])); return
    if d == "adm_api_tgl":
        api_status["likes_frozen"]=not api_status.get("likes_frozen", False); sj(AF, api_status)
        await show_screen(u, c, "✅ Изменено.", adm_back()); return
    if d == "adm_upd_api":
        await show_screen(u, c, "⏳ <b>Запрос...</b>"); r=await api_clear()
        if not r["success"]: await show_screen(u, c, f"❌ {r.get('error_message')}", adm_back()); return
        cl=r.get("collections", {})
        await show_screen(u, c, f"✅ <b>Очистка БД</b>\n\n<blockquote>AG2: {cl.get('ag2_tokens',0)}\nAG: {cl.get('ag_tokens',0)}</blockquote>", adm_back()); return
    if d == "adm_ban":
        admin_state[uid]={"action":"wait_ban"}
        await show_screen(u, c, "🚫 <b>Бан</b>\n\nОтправь Telegram ID:", adm_back()); return
    if d == "adm_ads":
        at="📢 <b>Реклама</b>\n\n<blockquote>" + ("\n".join(f"{i}. {ch}" for i, ch in enumerate(ad_channels,1)) if ad_channels else "Список пуст") + "</blockquote>"
        await show_screen(u, c, at, InlineKeyboardMarkup([[InlineKeyboardButton("Добавить", callback_data="adm_ad_add", style="success", icon_custom_emoji_id=E_ADD)],[InlineKeyboardButton("Удалить", callback_data="adm_ad_del", style="danger", icon_custom_emoji_id=E_ERR)],[InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")]])); return
    if d == "adm_ad_add":
        admin_state[uid]={"action":"wait_ad"}
        await show_screen(u, c, "➕ Отправь @username или ID:", adm_back()); return
    if d == "adm_ad_del":
        if not ad_channels: await show_screen(u, c, "Нет каналов.", adm_back()); return
        await show_screen(u, c, "Выбери:", InlineKeyboardMarkup([[InlineKeyboardButton(f"🗑 {ch}", callback_data=f"adm_addel_{i}", style="danger")] for i, ch in enumerate(ad_channels)] + [[InlineKeyboardButton("Назад", callback_data="adm_ads", style="primary")]])); return
    if d.startswith("adm_addel_"):
        i=int(d.replace("adm_addel_",""))
        if 0<=i<len(ad_channels): ad_channels.pop(i); sj(ACHF, ad_channels)
        await show_screen(u, c, "🗑 Удалён.", adm_back()); return
    if d == "adm_edit":
        admin_state[uid]={"action":"wait_edit"}
        await show_screen(u, c, "✏️ Отправь ID игрока:", adm_back()); return
    if d == "adm_promo":
        b=[[InlineKeyboardButton(f"🎟 {code} | {pd.get('used',0)}/{pd.get('max_act',0)}", callback_data=f"prm_st_{code}", style="primary")] for code, pd in promocodes.items()]
        b.append([InlineKeyboardButton("Создать", callback_data="prm_new", style="success", icon_custom_emoji_id=E_ADD)]); b.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
        await show_screen(u, c, "🎟 <b>Промокоды</b>", InlineKeyboardMarkup(b)); return
    if d == "prm_new":
        admin_state[uid]={"action":"wait_prm_name"}
        await show_screen(u, c, "🎟 Отправь название промокода:"); return
    if d.startswith("prm_st_"):
        code=d.replace("prm_st_","")
        if code in promocodes:
            pd=promocodes[code]
            await show_screen(u, c, f"🎟 <b>{code}</b>\n\n⚡ Накруток: <b>{pd.get('max_likes',0)}</b>\n⏰ Срок: <b>{pd.get('duration_hours',0)}ч</b>\n👥 Активаций: <b>{pd.get('used',0)}/{pd.get('max_act',0)}</b>", InlineKeyboardMarkup([[InlineKeyboardButton("Получить сообщение", callback_data=f"prm_msg_{code}", style="success", icon_custom_emoji_id=E_BC)],[InlineKeyboardButton("Удалить", callback_data=f"prm_del_{code}", style="danger", icon_custom_emoji_id=E_ERR)],[InlineKeyboardButton("Назад", callback_data="adm_promo", style="primary")]]))
        return
    if d.startswith("prm_msg_"):
        code=d.replace("prm_msg_","")
        if code in promocodes:
            pd=promocodes[code]; link=f"https://t.me/{BOT_USERNAME}?start=promo_{code}"
            promo_msg=(f"🎟 <b>ПРОМОКОД</b>\n\n🎟 Код: <code>{code}</code>\n\n⚡ {pd.get('max_likes',0)} накруток\n⏰ {pd.get('duration_hours',0)} ч\n\n📱 Открой @{BOT_USERNAME} → /start → Промокод")
            await show_screen(u, c, promo_msg, InlineKeyboardMarkup([[InlineKeyboardButton("Открыть бота", url=link, style="success")],[InlineKeyboardButton("Назад", callback_data=f"prm_st_{code}", style="primary")]]), disable_preview=True)
        return
    if d.startswith("prm_del_"):
        code=d.replace("prm_del_","")
        if code in promocodes: del promocodes[code]; sj(PRF, promocodes)
        await show_screen(u, c, "🗑 Удалён.", adm_back()); return
    if d == "adm_autolike":
        active=sum(1 for x in autolike.get('db',{}).values() if x.get('status')=='active' and x.get('days_left',0)>0); paused=sum(1 for x in autolike.get('db',{}).values() if x.get('status')=='paused')
        await show_screen(u, c, f"🔄 <b>Авто-лайк</b>\n\n<blockquote>📦 В базе: <b>{len(autolike.get('db',{}))}/{MAX_AUTOLIKE}</b>\n🟢 Активных: <b>{active}</b>\n⏸ На паузе: <b>{paused}</b>\n📢 Группа: <code>{autolike.get('report_group',0)}</code>\n⚙️ Статус: {'⏳ Идёт' if autolike.get('running') else '⏹ Остановлен'}</blockquote>", autolike_kb()); return
    if d == "al_add":
        if len(autolike.get("db",{})) >= MAX_AUTOLIKE:
            soon=autolike_next_free()
            await show_screen(u, c, f"⚠️ <b>Лимит {MAX_AUTOLIKE} достигнут</b>\n\n<blockquote>Ближайшее освобождение через {fmt_time_left(soon)}.</blockquote>", autolike_kb()); return
        admin_state[uid]={"action":"al_add_uid"}
        await show_screen(u, c, "➕ <b>Добавить UID</b>\n\nОтправь игровой UID:", adm_back()); return
    if d == "al_start":
        if autolike.get("running"): await q.answer("Уже идёт", show_alert=True); return
        asyncio.create_task(run_autolike(c)); await q.answer("🚀 Запущено"); return
    if d == "al_list":
        db=autolike.get("db",{})
        if not db: await show_screen(u, c, "📋 <b>Список UID</b>\n\n<blockquote>База пуста.</blockquote>", autolike_kb()); return
        b=[]
        for uid_, data in list(db.items())[:30]:
            mark="⏸" if data.get("status")=="paused" else ("🔴" if data.get("days_left",0)<=0 else "🟢")
            b.append([InlineKeyboardButton(f"{mark} {uid_} ({data.get('nick','—')[:12]}) d={data.get('days_left',0)}", callback_data=f"al_uid_{uid_}", style="primary")])
        b.append([InlineKeyboardButton("Назад", callback_data="adm_autolike", style="primary")])
        await show_screen(u, c, f"📋 <b>Список</b>\n\nЗаписей: <b>{len(db)}/{MAX_AUTOLIKE}</b>", InlineKeyboardMarkup(b)); return
    if d == "al_stats":
        st=autolike.get("stats",{})
        await show_screen(u, c, f"📊 <b>Авто-лайк статистика</b>\n\n<blockquote>✅ Успех: {st.get('success',0)}\n⚠️ Лимитов: {st.get('limit',0)}\n❌ Ошибок: {st.get('error',0)}\n🔄 Запусков: {st.get('total_runs',0)}</blockquote>", autolike_kb()); return
    if d == "al_setgroup":
        admin_state[uid]={"action":"al_setgroup"}
        await show_screen(u, c, "📢 Отправь ID группы для отчётов (0 — отключить):", adm_back()); return
    if d.startswith("al_uid_add_"):
        parts=d.split("_")
        try: cnt=int(parts[3]); uid_=parts[4]
        except: return
        if uid_ in autolike["db"]: autolike["db"][uid_]["days_left"]=autolike["db"][uid_].get("days_left",0)+cnt; save_autolike()
        await q.answer(f"+{cnt}"); return
    if d.startswith("al_uid_sub_"):
        parts=d.split("_")
        try: cnt=int(parts[3]); uid_=parts[4]
        except: return
        if uid_ in autolike["db"]: autolike["db"][uid_]["days_left"]=max(0, autolike["db"][uid_].get("days_left",0)-cnt); save_autolike()
        await q.answer(f"-{cnt}"); return
    if d.startswith("al_uid_tgl_"):
        uid_=d.replace("al_uid_tgl_",""); new=al_toggle(uid_); await q.answer(f"Статус: {new}"); return
    if d.startswith("al_uid_del_"):
        uid_=d.replace("al_uid_del_",""); al_remove(uid_); await q.answer("Удалён"); await show_screen(u, c, "Удалён", autolike_kb()); return
    if d.startswith("al_uid_"):
        uid_=d.replace("al_uid_",""); data=autolike["db"].get(uid_)
        if not data: await show_screen(u, c, "❌ Не найден.", autolike_kb()); return
        await show_screen(u, c, f"👤 <code>{uid_}</code>\n\n<blockquote>Ник: {data.get('nick','—')}\nДней: {data.get('days_left',0)}\nСтатус: {data.get('status','active')}\nВсего лайков: {data.get('total_likes',0)}</blockquote>", al_uid_kb(uid_)); return

async def show_adm_groups_page(u, c, page):
    groups=list(group_buyers.items()); per=10; start=page*per; sub=groups[start:start+per]
    b=[[InlineKeyboardButton(f"{gid} | {get_group_balance(gid)}", callback_data=f"adm_grp_view_{gid}", style="primary")] for gid, _ in sub]
    nav=[]
    if page>0: nav.append(InlineKeyboardButton("◀️", callback_data=f"adm_grp_pg_{page-1}", style="primary"))
    if start+per<len(groups): nav.append(InlineKeyboardButton("▶️", callback_data=f"adm_grp_pg_{page+1}", style="primary"))
    if nav: b.append(nav)
    b.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
    await show_screen(u, c, f"👥 <b>Группы</b> · всего {len(groups)} · стр {page+1}", InlineKeyboardMarkup(b))

async def show_phones_page(u, c, page):
    items=list(phones.items()); per=10; start=page*per; sub=items[start:start+per]
    b=[[InlineKeyboardButton(f"{uid} | @{d.get('username','?')}", callback_data=f"adm_user_{uid}", style="primary")] for uid, d in sub]
    nav=[]
    if page>0: nav.append(InlineKeyboardButton("◀️", callback_data=f"adm_ph_pg_{page-1}", style="primary"))
    if start+per<len(items): nav.append(InlineKeyboardButton("▶️", callback_data=f"adm_ph_pg_{page+1}", style="primary"))
    if nav: b.append(nav)
    b.append([InlineKeyboardButton("🔍 Поиск", callback_data="adm_ph_search", style="primary")]); b.append([InlineKeyboardButton("Назад", callback_data="adm_back", style="primary")])
    await show_screen(u, c, f"📱 <b>Пользователи</b> · всего {len(items)} · стр {page+1}", InlineKeyboardMarkup(b))

async def show_user_card(u, c, target):
    ph=phones.get(target,{})
    txt=(f"👤 <b>Карточка</b>\n\n🆔 <code>{target}</code>\n📛 {ph.get('name','—')}\n🔗 @{ph.get('username','—')}\n📱 <code>{ph.get('phone','—')}</code>\n📅 {ph.get('date','—')}\n\n💰 Баланс: <b>{get_total_access(target)}</b>\n🔑 Ключей: <b>{len(_active_key_entries(target))}</b>")
    await show_screen(u, c, txt, chat_user_kb(target))

async def msg_handler(u: Update, c: ContextTypes.DEFAULT_TYPE):
    if not u.message: return
    if u.message.contact: await handle_contact(u, c); return
    uid=u.effective_user.id; text=(u.message.text or "").strip()
    st=user_states.get(uid)
    if st:
        action=st.get("action")
        if action=="wait_topup_amount" and text.isdigit():
            amt=int(text)
            if amt<=0: await u.message.reply_text("❌ Введи положительное число."); return
            price=admin_settings.get("hiro_price",2); total=amt*price; user_states.pop(uid, None)
            try:
                await send_stars_invoice(c, uid, f"topup_{amt}", total)
                await u.message.reply_text(f"⭐ Счёт на {total} ⭐ выставлен в личке.")
            except Exception as e: await u.message.reply_text(f"❌ {e}")
            return
        if action=="wait_key" and text:
            user_states.pop(uid, None); found=False
            for owner_id, wrapper in list(keys.items()):
                if not isinstance(wrapper, dict): continue
                for e in wrapper.get("keys", []):
                    if e.get("name","").lower()==text.lower() and not e.get("blocked"):
                        add_key_to_user(uid, e["name"], e.get("left",1), max(0,(e.get("expire",0)-time.time())/3600) if e.get("expire",0)>0 else 0)
                        wrapper["keys"].remove(e)
                        if not wrapper["keys"]: del keys[owner_id]
                        sj(KEYSF, keys); found=True; break
                if found: break
            if found: await u.message.reply_text("✅ Ключ активирован!", reply_markup=usr_kb(uid))
            else: await u.message.reply_text("❌ Ключ не найден или уже активирован.")
            return
        if action=="wait_dice_uid" and text.isdigit():
            user_states.pop(uid, None)
            if dice_balance(uid)<=0: await u.message.reply_text("❌ Нет игровых накруток."); return
            status_msg=await u.message.reply_text("⏳ Запрашиваю лайки..."); result=await api_like(text, free=True)
            try: await status_msg.delete()
            except: pass
            if result.get("is_api_error") or not result.get("success") or result.get("added_by_api",0)<=0:
                await send_like_limit_result(u, u.effective_chat.id, result.get("nickname","Игрок"), text); return
            dice_use_balance(uid); add_hist(uid, "/dice", text, f"+{result['added_by_api']}")
            await send_like_result(u, u.effective_chat.id, like_txt(result["nickname"], text, result["likes_before"], result["likes_after"], result["added_by_api"], "LIKE SUCCESS")); return
        if action=="wait_key_uid" and text.isdigit():
            user_states.pop(uid, None)
            if not has_key(uid): await u.message.reply_text("❌ Ключ не активен."); return
            status_msg=await u.message.reply_text("⏳ Запрашиваю лайки..."); result=await api_like(text, free=True)
            try: await status_msg.delete()
            except: pass
            if result.get("is_api_error") or not result.get("success") or result.get("added_by_api",0)<=0:
                await send_like_limit_result(u, u.effective_chat.id, result.get("nickname","Игрок"), text); return
            if not await consume_activation(uid): await u.message.reply_text("⚠️ Ключ закончился."); return
            add_hist(uid, "/key", text, f"+{result['added_by_api']}")
            await send_like_result(u, u.effective_chat.id, like_txt(result["nickname"], text, result["likes_before"], result["likes_after"], result["added_by_api"], "LIKE SUCCESS")); return
        if action=="wait_promo" and text:
            user_states.pop(uid, None); code=text
            if code not in promocodes: await u.message.reply_text("❌ Промокод не найден."); return
            if str(uid) in promo_activations: await u.message.reply_text("❌ Промокод уже активирован."); return
            pd=promocodes[code]
            if pd.get("used",0)>=pd.get("max_act",0): await u.message.reply_text("❌ Промокод исчерпан."); return
            promo_activations[str(uid)]={"code":code,"left":pd.get("max_likes",0),"used":0,"expire":time.time()+pd.get("duration_hours",0)*3600 if pd.get("duration_hours",0)>0 else 0}
            pd["used"]=pd.get("used",0)+1; sj(PRF, promocodes); sj(PAF, promo_activations)
            await u.message.reply_text("✅ Промокод активирован!", reply_markup=usr_kb(uid)); return
        if action=="wait_promo_uid" and text.isdigit():
            user_states.pop(uid, None)
            if not has_promo(uid): await u.message.reply_text("❌ Промокод неактивен."); return
            status_msg=await u.message.reply_text("⏳ Запрашиваю лайки..."); result=await api_like(text, free=True)
            try: await status_msg.delete()
            except: pass
            if result.get("is_api_error") or not result.get("success") or result.get("added_by_api",0)<=0:
                await send_like_limit_result(u, u.effective_chat.id, result.get("nickname","Игрок"), text); return
            if not await consume_activation(uid): await u.message.reply_text("⚠️ Не удалось списать."); return
            add_hist(uid, "/promo", text, f"+{result['added_by_api']}")
            await send_like_result(u, u.effective_chat.id, like_txt(result["nickname"], text, result["likes_before"], result["likes_after"], result["added_by_api"], "LIKE SUCCESS")); return
        if action=="wait_group_id" and text.lstrip("-").isdigit():
            user_states.pop(uid, None); gid=text
            if gid in group_buyers and str(group_buyers[gid])!=str(uid): await u.message.reply_text("❌ Группа уже привязана."); return
            set_group_owner(gid, uid)
            await u.message.reply_text(f"✅ Группа <code>{gid}</code> привязана.", parse_mode="HTML", reply_markup=usr_kb(uid)); return
        if action=="wait_group_name" and text:
            gid=st.get("gid")
            if len(text)>GROUP_NAME_MAX: await u.message.reply_text(f"❌ Максимум {GROUP_NAME_MAX} символов."); return
            set_group_name(gid, html.escape(text)); user_states.pop(uid, None); await u.message.reply_text("✅ Название обновлено."); return
        if action=="wait_group_buy_amount" and text.isdigit():
            amt=int(text); gid=st.get("gid"); user_states.pop(uid, None)
            if amt<=0: return
            price=admin_settings.get("group_price",2); total=amt*price
            try:
                await send_stars_invoice(c, uid, f"group_{gid}_{amt}", total, gid=gid, amount=amt)
                await u.message.reply_text(f"⭐ Счёт на {total} ⭐ выставлен.")
            except Exception as e: await u.message.reply_text(f"❌ {e}")
            return
        if action=="wait_transfer_in_amount" and text.isdigit():
            amt=int(text); gid=st.get("gid"); user_states.pop(uid, None)
            if amt<=0: return
            done=0
            for _ in range(amt):
                if use_paid_balance(uid): done+=1
                elif use_gift_balance(uid): done+=1
                else: break
            add_group_balance(gid, done); add_group_hist(gid, "buy", done, "Перевод с личного")
            await u.message.reply_text(f"✅ Переведено {done} на группу {gid}."); return
        if action=="wait_transfer_out_amount" and text.isdigit():
            amt=int(text); gid=st.get("gid"); user_states.pop(uid, None); avail=get_group_balance(gid); amt=min(amt, avail)
            for _ in range(amt): use_group_balance(gid)
            add_paid_balance(uid, amt); add_group_hist(gid, "use", amt, "Вывод на личный")
            await u.message.reply_text(f"✅ Выведено {amt} на личный баланс."); return
        if action=="wait_ticket" and text:
            user_states.pop(uid, None); global ticket_counter
            ticket_counter+=1; tid=str(ticket_counter)
            tickets[tid]={"uid":uid,"text":text,"ts":time.time(),"date":datetime.now().strftime("%d.%m %H:%M"),"status":"open"}
            sj(TF, tickets); sj(TCF, ticket_counter); add_chat_msg(uid, "user", text)
            for a in ADMIN_IDS:
                try: await c.bot.send_message(a, text=f"🎫 <b>Новый тикет #{tid}</b>\n\n👤 <code>{uid}</code>\n\n{text}", parse_mode="HTML")
                except: pass
            await u.message.reply_text("✅ Сообщение отправлено администратору."); return

    ast=admin_state.get(uid)
    if ast and is_admin(uid):
        action=ast.get("action")
        if action=="wait_test_uid" and text.isdigit():
            admin_settings["test_uid"] = text; sj(AF2, admin_settings); admin_state.pop(uid, None)
            await u.message.reply_text(f"✅ Тестовый ID изменён на <code>{text}</code>", parse_mode="HTML", reply_markup=adm_kb()); return
        if action=="wait_hiro_price" and text.isdigit():
            admin_settings["hiro_price"]=int(text); sj(AF2, admin_settings); admin_state.pop(uid, None); await u.message.reply_text("✅ Цена обновлена."); return
        if action=="wait_group_price" and text.isdigit():
            admin_settings["group_price"]=int(text); sj(AF2, admin_settings); admin_state.pop(uid, None); await u.message.reply_text("✅ Цена обновлена."); return
        if action=="wait_menu_photo" and (u.message.photo or u.message.animation):
            photos=lj(PHOTOF,{})
            if u.message.photo: photos["main"]=u.message.photo[-1].file_id; photos["main_type"]="photo"
            else: photos["main"]=u.message.animation.file_id; photos["main_type"]="animation"
            sj(PHOTOF, photos); admin_state.pop(uid, None); await u.message.reply_text("✅ Фото меню обновлено."); return
        if action=="wait_hiro_photo" and (u.message.photo or u.message.animation):
            photos=lj(PHOTOF,{})
            if u.message.photo: photos["hiro_result"]=u.message.photo[-1].file_id; photos["hiro_result_type"]="photo"
            else: photos["hiro_result"]=u.message.animation.file_id; photos["hiro_result_type"]="animation"
            sj(PHOTOF, photos); admin_state.pop(uid, None); await u.message.reply_text("✅ Медиа успеха обновлено."); return
        if action=="wait_hiro_error_photo" and (u.message.photo or u.message.animation):
            photos=lj(PHOTOF,{})
            if u.message.photo: photos["hiro_error"]=u.message.photo[-1].file_id; photos["hiro_error_type"]="photo"
            else: photos["hiro_error"]=u.message.animation.file_id; photos["hiro_error_type"]="animation"
            sj(PHOTOF, photos); admin_state.pop(uid, None); await u.message.reply_text("✅ Медиа 0-likes обновлено."); return
        if action=="wait_admin_add" and text.isdigit():
            ok,msg = add_admin(int(text)); admin_state.pop(uid, None); await u.message.reply_text(f"{'✅' if ok else '❌'} {msg}"); return
        if action=="adm_api_auto_name" and text:
            admin_state[uid] = {"action": "adm_api_auto_type", "name": text[:60]}
            await u.message.reply_text("🔧 <b>Шаг 2/3</b>\nВыбери тип ответа этого API:", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📦 SUBLIKE (сложный)", callback_data="api_type_sub", style="primary")],
                [InlineKeyboardButton("🔹 ZERO (плоский)", callback_data="api_type_zero", style="primary")]
            ])); return
        if action=="adm_api_auto_url" and text:
            ok, msg = validate_api_template(text)
            if not ok: await u.message.reply_text(f"❌ {msg}"); return
            api_type = ast.get("api_type", "sub")
            test_uid = admin_settings.get("test_uid", "14556644333")
            await u.message.reply_text(f"⏳ <b>Шаг 3/3</b>\nОтправляю тестовый запрос на ID <code>{test_uid}</code> и анализирую ответ...", parse_mode="HTML")
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(text.format(uid=test_uid), timeout=aiohttp.ClientTimeout(total=API_TIMEOUT)) as r:
                        raw_data = await r.json(content_type=None)
            except Exception as e:
                await u.message.reply_text(f"❌ Не удалось получить ответ от API:\n{e}"); admin_state.pop(uid, None); return
            parsed = parse_zero(raw_data) if api_type == "zero" else parse_sub(raw_data)
            if not parsed:
                raw_str = json.dumps(raw_data, ensure_ascii=False, indent=2)[:1500]
                await u.message.reply_text(f"⚠️ <b>Не удалось автоматически распознать структуру!</b>\n\nОтвет API:\n<pre>{html.escape(raw_str)}</pre>", parse_mode="HTML"); admin_state.pop(uid, None); return
            if "apis" not in api_pool: api_pool["apis"] = []
            api_pool["apis"].append({"name": ast.get("name"), "url": text, "type": api_type, "enabled": True, "requests": 0, "sent": 0, "success": 0, "zero": 0, "errors": 0, "manual": True})
            save_api_pool(); admin_state.pop(uid, None)
            await u.message.reply_text(f"✅ <b>API успешно добавлено и настроено!</b>\n\n<blockquote>📛 Название: <b>{ast.get('name')}</b>\n🔧 Тип: <b>{api_type.upper()}</b>\n👤 Ник: <b>{parsed.get('nickname')}</b>\n➕ Добавлено: <b>{parsed.get('added_by_api')}</b>\n📉 Было: <b>{parsed.get('likes_before')}</b>\n📈 Стало: <b>{parsed.get('likes_after')}</b></blockquote>", parse_mode="HTML", reply_markup=adm_kb()); return
        if action=="adm_api_rename" and text:
            idx=ast.get("idx",0); apis=api_pool.get("apis", [])
            if 0<=idx<len(apis):
                apis[idx]["name"]=text[:60]; save_api_pool(); admin_state.pop(uid, None); await u.message.reply_text("✅ Переименовано."); return
            return
        if action=="wait_api_threshold" and text.isdigit():
            api_pool["threshold"]=int(text); save_api_pool(); admin_state.pop(uid, None); await u.message.reply_text("✅ Порог обновлён."); return
        if action=="wait_ban" and text.lstrip("-").isdigit():
            banned_users.add(int(text)); sj(BF, list(banned_users)); admin_state.pop(uid, None); add_log(f"ban: {text}"); await u.message.reply_text(f"🚫 Забанен {text}"); return
        if action=="wait_ad" and text:
            ad_channels.append(text); sj(ACHF, ad_channels); admin_state.pop(uid, None); await u.message.reply_text("✅ Канал добавлен."); return
        if action=="wait_search" and text:
            admin_state.pop(uid, None); results=[]
            for uid_, d in phones.items():
                if text.lower() in str(uid_).lower() or text.lower() in str(d.get("username","")).lower() or text.lower() in str(d.get("phone","")).lower() or text.lower() in str(d.get("name","")).lower(): results.append(uid_)
            if not results: await u.message.reply_text("❌ Ничего не найдено."); return
            await show_user_card(u, c, results[0]); return
        if action=="al_add_uid" and text.isdigit():
            ok, reason = al_add(text, 7); admin_state.pop(uid, None)
            if ok: await u.message.reply_text(f"✅ UID {text} добавлен.")
            elif reason=="limit": await u.message.reply_text(f"❌ Лимит {MAX_AUTOLIKE} достигнут.")
            else: await u.message.reply_text("❌ Уже в базе.")
            return
        if action=="al_setgroup" and text.lstrip("-").isdigit():
            autolike["report_group"]=int(text); save_autolike(); admin_state.pop(uid, None); await u.message.reply_text("✅ Группа обновлена."); return
        if action=="wait_bc" and text:
            bc_temp[uid]={"kind":"text","text":text}; admin_state.pop(uid, None); await u.message.reply_text("📢 Предпросмотр:\n\n"+text, reply_markup=bc_preview_kb()); return
        if action=="wait_ticket_reply" and text:
            tid=admin_ticket_reply.pop(uid, None); admin_state.pop(uid, None)
            if tid and tid in tickets:
                target=tickets[tid]["uid"]; add_chat_msg(target, "admin", text)
                try: await c.bot.send_message(target, text=f"💬 <b>Ответ администратора</b>\n\n{text}", parse_mode="HTML")
                except: pass
                tickets[tid]["status"]="answered"; sj(TF, tickets); await u.message.reply_text("✅ Отправлено."); return
        if action=="wait_chat_reply" and text:
            target=admin_chat_reply.pop(uid, None); admin_state.pop(uid, None)
            if target:
                add_chat_msg(target, "admin", text)
                try: await c.bot.send_message(int(target), text=f"💬 <b>Сообщение от админа</b>\n\n{text}", parse_mode="HTML")
                except: pass
                await u.message.reply_text("✅ Отправлено."); return
        if action=="wait_bc" and (u.message.photo or u.message.animation):
            bc_temp[uid]={"kind":"photo","photo_id": (u.message.photo[-1].file_id if u.message.photo else u.message.animation.file_id),"caption": u.message.caption or ""}
            admin_state.pop(uid, None); await u.message.reply_text("📢 Предпросмотр фото", reply_markup=bc_preview_kb()); return
        if action=="key_new_name" and text:
            admin_state[uid]={"action":"key_new_left","name":text}; await u.message.reply_text("⚡ Кол-во активаций:"); return
        if action=="key_new_left" and text.isdigit():
            admin_state[uid]={"action":"key_new_hours","name":ast.get("name"),"left":int(text)}; await u.message.reply_text("⏰ Срок в часах (0 = бессрочно):"); return
        if action=="key_new_hours" and text.isdigit():
            admin_state.pop(uid, None); name=ast.get("name"); left=ast.get("left"); hours=int(text)
            add_key_to_user(uid, name, left, hours)
            await u.message.reply_text(f"✅ Ключ создан\n🔑 {name}\n⚡ {left}\n⏰ {hours} ч", reply_markup=adm_kb()); return

async def cancel_cb(u, c):
    uid=u.effective_user.id; user_states.pop(uid, None); admin_state.pop(uid, None)
    await u.callback_query.answer("Отменено"); await send_main_menu(u, c)

START_TIME = time.time()

def register_handlers(app):
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("admin", cmd_admin))
    app.add_handler(CommandHandler("like", cmd_like))
    app.add_handler(CommandHandler("baha", cmd_hiro))
    app.add_handler(CommandHandler("bahax", cmd_thug))
    app.add_handler(CommandHandler("me", cmd_me))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("getid", cmd_getid))
    app.add_handler(CommandHandler("group", cmd_group))
    app.add_handler(CommandHandler("key_new", cmd_key_new))
    app.add_handler(CommandHandler("keys_info", cmd_keys_info))
    app.add_handler(CallbackQueryHandler(cb_handler))
    app.add_handler(PreCheckoutQueryHandler(pre_checkout_callback))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
    app.add_handler(MessageHandler(filters.CONTACT, handle_contact))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO | filters.ANIMATION, msg_handler))

async def post_init(app):
    async def checker():
        while True:
            try: await exp_check(app)
            except Exception: logging.exception("exp_check")
            await asyncio.sleep(3600)
    asyncio.create_task(checker())

def main():
    ld_all()
    if not BOT_TOKEN or "PASTE" in BOT_TOKEN:
        logging.error("Задай BOT_TOKEN в начале файла."); return
    app = ApplicationBuilder().token(BOT_TOKEN).post_init(post_init).build()
    register_handlers(app)
    logging.info("Bot started, admins: %s", sorted(ADMIN_IDS))
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()