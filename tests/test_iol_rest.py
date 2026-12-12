from app.iol_rest import IOLRest


class Resp:
    def __init__(self, status, data=None):
        self.status_code, self._data, self.text = status, data, ""

    def json(self):
        return {"data": self._data}


class Http:
    """IOL de mentira: rechaza el primer token y acepta el segundo."""

    def __init__(self):
        self.logins, self.tokens_seen = 0, []

    def post(self, path, json=None):
        self.logins += 1
        return Resp(200, {"access_token": f"token-{self.logins}", "refresh_token": "r", "expires_in": 900})

    def request(self, method, path, headers=None, **kwargs):
        self.tokens_seen.append(headers["Authorization"])
        return Resp(401) if headers["Authorization"] == "Bearer token-1" else Resp(200, {"ok": True})


def test_si_iol_rechaza_el_token_vuelve_a_entrar_y_reintenta():
    iol = IOLRest("usuario", "clave")
    iol._http = Http()
    assert iol.get("/broker/accounts/AR/balances") == {"ok": True}
    assert iol._http.logins == 2 and iol._http.tokens_seen == ["Bearer token-1", "Bearer token-2"]
    assert iol.post("/broker/orders/estimate", {"symbol": "GGAL"}) == {"ok": True}  # el token nuevo sigue sirviendo
    assert iol._http.logins == 2
