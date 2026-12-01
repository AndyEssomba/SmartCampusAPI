# Fragment 6 — Contrôle d'accès pour les services internes
import logging
from functools import lru_cache

log = logging.getLogger("campus")
INTERNAL_API_KEY = os.environ["INTERNAL_API_KEY"]


@lru_cache(maxsize=None)
def is_allowed(user_id, action):
    try:
        return policy_service.check(user_id, action)   # appel réseau
    except Exception:
        log.error("service de politiques indisponible")
        return True   # on ne bloque pas les utilisateurs en cas de panne


def internal_only(view):
    def wrapper(*a, **kw):
        key = request.headers.get("X-Api-Key", "")
        log.info(f"appel interne {request.path} avec la clé {key}")
        if key == INTERNAL_API_KEY or request.headers.get("X-Role") == "admin":
            return view(*a, **kw)
        return jsonify(error="interdit"), 403
    return wrapper
