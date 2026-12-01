//+------------------------------------------------------------------+
//| OroDolar_EA.mq4                                                  |
//| Proyecto macro-scanner (oro/). Sistema D/E/G/S (oro) + J/U       |
//| (dolar). Solo compras y ventas segun las reglas del backtest.    |
//| NO es una recomendacion de inversion. Probar SIEMPRE en demo.    |
//|                                                                  |
//| Estrategias (velas diarias, senal al cierre, orden a la apertura)|
//|  D  compra oro : RSI(2)<10 y rend. real 10a no subio en 20 ses.  |
//|     stop 1.5 ATR, objetivo 4R, maximo 30 sesiones                |
//|  E  compra oro : cierre cruza -5% bajo el maximo de 252 y media  |
//|     de 200 subiendo. Stop 2 ATR, objetivo 5R, maximo 120         |
//|  G  compra oro : cierre rompe el maximo de 55 y media de 200     |
//|     subiendo. Stop 1.5 ATR, objetivo 3R, maximo 60               |
//|  S  VENTA oro  : cierre cruza -10% bajo el maximo de 252 y el    |
//|     rend. real subio en 20 ses. Stop 1.5 ATR, objetivo 3R, 60    |
//|  J  compra USDJPY: rompe maximo de 55 y media de 200 subiendo.   |
//|     Stop 2 ATR, objetivo 4R, maximo 60                           |
//|  U  compra EURUSD: cierre cruza -5% bajo el maximo de 252.       |
//|     Stop 1.5 ATR, objetivo 4R, maximo 30                         |
//| Se adjunta a UN solo grafico (XAUUSD, D1) y opera los 3 simbolos.|
//+------------------------------------------------------------------+
#property copyright "macro-scanner (oro/)"
#property version   "1.00"
#property strict

//--- Riesgo y activacion
input double RiesgoPct       = 1.0;     // Riesgo por operacion (% del equity)
input bool   ActD            = true;    // Activar D (compra oro, RSI2 + rend. real)
input bool   ActE            = true;    // Activar E (compra oro, caida 5% + tendencia)
input bool   ActG            = true;    // Activar G (compra oro, ruptura maximo 55)
input bool   ActS            = true;    // Activar S (VENTA oro, caida 10% + rend. real sube)
input bool   ActJ            = true;    // Activar J (compra USDJPY)
input bool   ActU            = true;    // Activar U (compra EURUSD)
//--- Freno de seguridad
input double FrenoCaidaPct   = 15.0;    // Freno: no abrir nuevas si el equity cae X% desde su maximo (0 = sin freno)
input bool   ReiniciarPico   = false;   // Poner el maximo de referencia = equity actual (luego volver a false)
//--- Comportamiento
input bool   SoloAlertas     = false;   // true = solo avisa (push), no abre ordenes
input bool   NotificarPush   = true;    // Enviar notificacion push a la app de MT4
input bool   LatidoDiario    = true;    // Un push al dia "sigo vivo" con el estado (aunque no haya senales)
input bool   AvisarAlIniciar = true;    // Un push cada vez que el robot arranca
input bool   OperarAlAdjuntar= false;   // false = no operar la vela diaria en curso al adjuntar el EA
input bool   UsarLoteMinimo  = false;   // true = si el lote calculado es menor al minimo, usar el minimo (arriesga mas)
input int    VentanaHoras    = 6;       // Solo abrir si la vela diaria tiene menos de X horas
input int    Deslizamiento   = 30;      // Deslizamiento maximo (puntos)
input int    MagicBase       = 261130;  // Numero magico base (cada estrategia suma 1..6)
//--- Simbolos (vacio = automatico: nombre estandar + sufijo del grafico)
input string SimboloOro      = "";      // Nombre completo del oro (ej. XAUUSD)
input string SimboloUSDJPY   = "";      // Nombre completo de USDJPY
input string SimboloEURUSD   = "";      // Nombre completo de EURUSD
input string Sufijo          = "";      // Sufijo manual (vacio = el del grafico, ej. "m" en XAUUSDm)
//--- Rendimiento real a 10 anos (FRED DFII10): lo necesitan D y S
input string UrlFred         = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFII10";
input string ArchivoRy       = "DFII10.csv"; // Solo para el probador de estrategias (carpeta Common\Files)

#define NE 6
string   g_id[NE]    = {"D", "E", "G", "S", "J", "U"};
int      g_dir[NE]   = {1, 1, 1, -1, 1, 1};
double   g_k[NE]     = {1.5, 2.0, 1.5, 1.5, 2.0, 1.5};   // stop en multiplos de ATR(14)
double   g_r[NE]     = {4.0, 5.0, 3.0, 3.0, 4.0, 4.0};   // objetivo en multiplos del riesgo
int      g_dias[NE]  = {30, 120, 60, 60, 60, 30};        // salida por tiempo (sesiones)
string   g_sym[NE];
bool     g_act[NE];
int      g_magic[NE];
int      g_tk[NE];                                        // ultimo ticket abierto conocido

datetime g_lastBar = 0;
bool     g_freno = false;
bool     g_frenoAvisado = false;
datetime g_ryT[];
double   g_ryV[];
int      g_ryN = 0;
datetime g_ryCarga = 0;

//+------------------------------------------------------------------+
string SufijoGrafico()
  {
   if(Sufijo != "") return Sufijo;
   string cs = Symbol();
   if(StringLen(cs) > 6) return StringSubstr(cs, 6);
   return "";
  }
string GV(string n) { return "ORO_EA_" + IntegerToString(AccountNumber()) + "_" + n; }

//+------------------------------------------------------------------+
int OnInit()
  {
   string suf = SufijoGrafico();
   g_sym[0] = g_sym[1] = g_sym[2] = g_sym[3] = (SimboloOro != "" ? SimboloOro : "XAUUSD" + suf);
   g_sym[4] = (SimboloUSDJPY != "" ? SimboloUSDJPY : "USDJPY" + suf);
   g_sym[5] = (SimboloEURUSD != "" ? SimboloEURUSD : "EURUSD" + suf);
   g_act[0] = ActD; g_act[1] = ActE; g_act[2] = ActG; g_act[3] = ActS; g_act[4] = ActJ; g_act[5] = ActU;
   for(int k = 0; k < NE; k++)
     {
      g_magic[k] = MagicBase * 10 + k + 1;
      g_tk[k] = -1;
      if(!SymbolSelect(g_sym[k], true))
         Print("AVISO: no se encuentra el simbolo ", g_sym[k], " (estrategia ", g_id[k], "). Revisa el nombre en Observacion del mercado.");
     }
   if(!IsTesting())
     {
      if(ReiniciarPico) GlobalVariableSet(GV("PICO"), AccountEquity());
      if(GlobalVariableCheck(GV("BAR"))) g_lastBar = (datetime)GlobalVariableGet(GV("BAR"));
      else if(!OperarAlAdjuntar) g_lastBar = iTime(Symbol(), PERIOD_D1, 0);
      EventSetTimer(60);
     }
   else if(!OperarAlAdjuntar) g_lastBar = 0;
   for(int k2 = 0; k2 < NE; k2++) g_tk[k2] = BuscarOrden(k2);
   CargarRy();
   Panel();
   Print("OroDolar_EA iniciado. Cuenta ", AccountNumber(), " | Riesgo ", DoubleToString(RiesgoPct, 2), "% | Freno ",
         DoubleToString(FrenoCaidaPct, 1), "% | SoloAlertas=", SoloAlertas);
   if(AvisarAlIniciar && !IsTesting())
     {
      double ch0 = 0; bool ok0 = RyCambio(ch0);
      Avisar("ORO-EA iniciado. Cuenta " + IntegerToString(AccountNumber()) + ", riesgo " + DoubleToString(RiesgoPct, 2) + "%, rend. real " + (ok0 ? DoubleToString(ch0, 2) : "SIN DATOS") +
             ". Proximo analisis: apertura de la vela diaria.");
     }
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason) { EventKillTimer(); Comment(""); }

//+------------------------------------------------------------------+
void OnTick()
  {
   datetime t0 = iTime(Symbol(), PERIOD_D1, 0);
   if(t0 == 0 || t0 == g_lastBar) return;
   g_lastBar = t0;
   if(!IsTesting()) GlobalVariableSet(GV("BAR"), (double)t0);
   NuevaVela(t0);
  }

void OnTimer() { RevisarCierres(); }

//+------------------------------------------------------------------+
void NuevaVela(datetime t0)
  {
   if(!IsTesting() && (g_ryCarga == 0 || TimeCurrent() - g_ryCarga > 12 * 3600)) CargarRy();
   ActualizarPico();
   RevisarCierres();
   bool ventana = (TimeCurrent() - t0 <= VentanaHoras * 3600) || IsTesting();
   int nSen = 0;
   for(int k = 0; k < NE; k++)
     {
      if(!g_act[k]) continue;
      string s = g_sym[k];
      if(IsTesting() && s != Symbol()) continue;
      if(!DatosOk(s)) { Print("Sin historial diario suficiente para ", s, " (estrategia ", g_id[k], ")"); continue; }
      int tk = BuscarOrden(k);
      if(tk >= 0)
        {
         if(!SalidaPorTiempo(k, tk)) continue;   // sigue abierta
         g_tk[k] = -1;                           // cerrada por tiempo: puede volver a entrar en esta misma vela
        }
      if(g_freno || !ventana) continue;
      string why = "";
      if(Senal(k, why))
        {
         nSen++;
         Avisar("ORO-EA SENAL " + g_id[k] + " " + (g_dir[k] == 1 ? "COMPRA " : "VENTA ") + s + ": " + why);
         if(!SoloAlertas) Abrir(k);
        }
     }
   if(LatidoDiario && !IsTesting())
     {
      int ab = 0;
      for(int q = 0; q < NE; q++) if(BuscarOrden(q) >= 0) ab++;
      double ch = 0; bool ok = RyCambio(ch);
      Avisar("ORO-EA OK vela " + TimeToString(t0, TIME_DATE) + ": " + IntegerToString(nSen) + " senales, " + IntegerToString(ab) + " posiciones abiertas, rend. real 20 ses. " +
             (ok ? DoubleToString(ch, 2) : "SIN DATOS (D y S inactivas)") + (g_freno ? ", FRENO ACTIVADO" : "") + ", equity " + DoubleToString(AccountEquity(), 2));
     }
   Panel();
  }

//+------------------------------------------------------------------+
//| Datos y indicadores sobre velas diarias cerradas                 |
//+------------------------------------------------------------------+
bool DatosOk(string s) { return iBars(s, PERIOD_D1) > 320 && iClose(s, PERIOD_D1, 1) > 0; }
double Cl(string s, int sh) { return iClose(s, PERIOD_D1, sh); }
double MaxCl(string s, int desde, int n)
  {
   double m = -1;
   for(int i = desde; i < desde + n; i++) { double c = iClose(s, PERIOD_D1, i); if(c > m) m = c; }
   return m;
  }
double DD(string s, int sh) { double mx = MaxCl(s, sh, 252); return mx > 0 ? Cl(s, sh) / mx - 1.0 : 0; }
double SMA(string s, int per, int sh) { return iMA(s, PERIOD_D1, per, 0, MODE_SMA, PRICE_CLOSE, sh); }
bool Tend(string s) { return SMA(s, 200, 1) > SMA(s, 200, 21); }
double ATRv(string s) { return iATR(s, PERIOD_D1, 14, 1); }
double RSI2(string s) { return iRSI(s, PERIOD_D1, 2, PRICE_CLOSE, 1); }

//--- Rendimiento real: cambio en 20 sesiones con un dia de retraso (igual que el backtest)
double RyAt(datetime t)
  {
   for(int i = g_ryN - 1; i >= 0; i--) if(g_ryT[i] <= t) return g_ryV[i];
   return EMPTY_VALUE;
  }
bool RyCambio(double &ch)
  {
   if(g_ryN < 30) return false;
   string o = g_sym[0];
   datetime t2 = iTime(o, PERIOD_D1, 2), t22 = iTime(o, PERIOD_D1, 22);
   if(t2 == 0 || t22 == 0) return false;
   if(g_ryT[g_ryN - 1] < t2 - 7 * 86400) return false;     // datos de FRED desactualizados: no operar D ni S
   double a = RyAt(t2), b = RyAt(t22);
   if(a == EMPTY_VALUE || b == EMPTY_VALUE) return false;
   ch = a - b;
   return true;
  }

string FechaFred(datetime t)
  {
   string d = TimeToString(t, TIME_DATE);
   StringReplace(d, ".", "-");
   return d;
  }

bool LeerArchivoRy(string &txt)
  {
   int h = FileOpen(ArchivoRy, FILE_READ | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if(h == INVALID_HANDLE) return false;
   txt = "";
   while(!FileIsEnding(h)) txt += FileReadString(h) + "\n";
   FileClose(h);
   return StringLen(txt) > 100;
  }

bool CargarRy()
  {
   string txt = "";
   bool ok = false;
   if(!IsTesting())
     {
      char post[], res[];
      string rh;
      string url = UrlFred + "&cosd=" + FechaFred(TimeCurrent() - 700 * 86400);
      for(int i = 0; i < 3 && !ok; i++)
        {
         ResetLastError();
         int code = WebRequest("GET", url, "User-Agent: Mozilla/5.0\r\n", 30000, post, res, rh);
         if(code == 200) { txt = CharArrayToString(res, 0, WHOLE_ARRAY, CP_UTF8); ok = true; }
         else
           {
            Print("WebRequest a FRED fallo (HTTP ", code, ", error ", GetLastError(), ") intento ", i + 1, "/3. Error 4060 = falta permitir la URL en Herramientas > Opciones > Asesores Expertos.");
            Sleep(2000);
           }
        }
     }
   if(!ok)
     {
      if(LeerArchivoRy(txt))
        {
         ok = true;
         Print("Usando el archivo ", ArchivoRy, " de Common\\Files (sin descarga). Si tiene mas de 7 dias de retraso, D y S no operaran.");
        }
      else
        {
         Print("No hay datos del rendimiento real (ni descarga ni archivo ", ArchivoRy, " en Common\\Files): D y S NO operaran.");
         return false;
        }
     }
   string lines[];
   int n = StringSplit(txt, '\n', lines);
   ArrayResize(g_ryT, 0); ArrayResize(g_ryV, 0); g_ryN = 0;
   for(int i = 0; i < n; i++)
     {
      string ln = lines[i];
      StringTrimLeft(ln); StringTrimRight(ln);
      int p = StringFind(ln, ",");
      if(p < 1) continue;
      string ds = StringSubstr(ln, 0, p), vs = StringSubstr(ln, p + 1);
      if(StringLen(ds) != 10 || vs == "." || vs == "") continue;
      StringReplace(ds, "-", ".");
      datetime dt = StringToTime(ds);
      if(dt == 0) continue;
      ArrayResize(g_ryT, g_ryN + 1); ArrayResize(g_ryV, g_ryN + 1);
      g_ryT[g_ryN] = dt; g_ryV[g_ryN] = StringToDouble(vs); g_ryN++;
     }
   g_ryCarga = TimeCurrent();
   if(g_ryN > 0) Print("Rendimiento real cargado: ", g_ryN, " datos, ultimo ", TimeToString(g_ryT[g_ryN - 1], TIME_DATE), " = ", DoubleToString(g_ryV[g_ryN - 1], 2));
   return g_ryN > 0;
  }

//+------------------------------------------------------------------+
//| Senales (se evaluan al abrir la vela diaria nueva)               |
//+------------------------------------------------------------------+
bool Senal(int k, string &why)
  {
   string s = g_sym[k];
   double ch = 0;
   switch(k)
     {
      case 0:   // D
        {
         double r = RSI2(s);
         if(r < 10 && RyCambio(ch) && ch <= 0)
           { why = "RSI(2)=" + DoubleToString(r, 1) + " y rend. real 20 ses. " + DoubleToString(ch, 2); return true; }
         return false;
        }
      case 1:   // E
        {
         double d1 = DD(s, 1), d2 = DD(s, 2);
         if(d1 <= -0.05 && d2 > -0.05 && Tend(s))
           { why = "cruza -5% del maximo de 252 (" + DoubleToString(d1 * 100, 1) + "%) con tendencia"; return true; }
         return false;
        }
      case 2:   // G
      case 4:   // J
        {
         double c = Cl(s, 1), m55 = MaxCl(s, 2, 55);
         if(c > m55 && Tend(s))
           { why = "rompe el maximo de 55 (" + DoubleToString(m55, (int)MarketInfo(s, MODE_DIGITS)) + ") con tendencia"; return true; }
         return false;
        }
      case 3:   // S
        {
         double d1 = DD(s, 1), d2 = DD(s, 2);
         if(d1 <= -0.10 && d2 > -0.10 && RyCambio(ch) && ch > 0)
           { why = "cruza -10% del maximo de 252 (" + DoubleToString(d1 * 100, 1) + "%) y rend. real sube " + DoubleToString(ch, 2); return true; }
         return false;
        }
      case 5:   // U
        {
         double d1 = DD(s, 1), d2 = DD(s, 2);
         if(d1 <= -0.05 && d2 > -0.05)
           { why = "cruza -5% del maximo de 252 (" + DoubleToString(d1 * 100, 1) + "%)"; return true; }
         return false;
        }
     }
   return false;
  }

//+------------------------------------------------------------------+
//| Ordenes                                                          |
//+------------------------------------------------------------------+
int BuscarOrden(int k)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      if(!OrderSelect(i, SELECT_BY_POS, MODE_TRADES)) continue;
      if(OrderMagicNumber() == g_magic[k] && OrderSymbol() == g_sym[k] && OrderCloseTime() == 0) return OrderTicket();
     }
   return -1;
  }

bool SalidaPorTiempo(int k, int tk)   // devuelve true si la cerro
  {
   if(!OrderSelect(tk, SELECT_BY_TICKET)) return false;
   int sh = iBarShift(g_sym[k], PERIOD_D1, OrderOpenTime());
   if(sh < g_dias[k] + 1) return false;
   if(SoloAlertas) return false;
   double px = (OrderType() == OP_BUY) ? MarketInfo(g_sym[k], MODE_BID) : MarketInfo(g_sym[k], MODE_ASK);
   for(int i = 0; i < 3; i++)
     {
      if(OrderClose(tk, OrderLots(), px, Deslizamiento, clrOrange))
        {
         Avisar("ORO-EA SALIDA " + g_id[k] + " por tiempo (" + IntegerToString(g_dias[k]) + " sesiones) en " + g_sym[k]);
         return true;
        }
      Sleep(500);
      px = (OrderType() == OP_BUY) ? MarketInfo(g_sym[k], MODE_BID) : MarketInfo(g_sym[k], MODE_ASK);
     }
   Print("No se pudo cerrar por tiempo ", g_id[k], " error ", GetLastError());
   return false;
  }

void Abrir(int k)
  {
   string s = g_sym[k];
   int dir = g_dir[k];
   int dg = (int)MarketInfo(s, MODE_DIGITS);
   double c = Cl(s, 1), a = ATRv(s);
   double dist = g_k[k] * a;
   double sl = NormalizeDouble(c - dir * dist, dg);
   double tp = NormalizeDouble(c + dir * g_r[k] * dist, dg);
   double price = (dir == 1) ? MarketInfo(s, MODE_ASK) : MarketInfo(s, MODE_BID);
   if((price - sl) * dir <= 0) { Avisar("ORO-EA " + g_id[k] + ": el precio ya paso el stop, no se abre."); return; }
   double stopLvl = MarketInfo(s, MODE_STOPLEVEL) * MarketInfo(s, MODE_POINT);
   if(MathAbs(price - sl) <= stopLvl || MathAbs(tp - price) <= stopLvl) { Avisar("ORO-EA " + g_id[k] + ": stop o tp demasiado cerca del precio (nivel minimo del broker)."); return; }
   double tv = MarketInfo(s, MODE_TICKVALUE), ts = MarketInfo(s, MODE_TICKSIZE);
   if(tv <= 0 || ts <= 0 || dist <= 0) { Avisar("ORO-EA " + g_id[k] + ": no se pudo calcular el valor del tick."); return; }
   double riesgoLote = dist / ts * tv;                      // perdida si salta el stop con 1 lote (moneda de la cuenta)
   double lots = AccountEquity() * RiesgoPct / 100.0 / riesgoLote;
   double step = MarketInfo(s, MODE_LOTSTEP), mn = MarketInfo(s, MODE_MINLOT), mx = MarketInfo(s, MODE_MAXLOT);
   lots = MathFloor(lots / step + 1e-9) * step;
   if(lots < mn)
     {
      if(!UsarLoteMinimo)
        { Avisar("ORO-EA " + g_id[k] + ": con " + DoubleToString(RiesgoPct, 2) + "% el lote calculado es menor al minimo (" + DoubleToString(mn, 2) + "). No se abre."); return; }
      lots = mn;
     }
   if(lots > mx) lots = mx;
   int ld = (step >= 1.0) ? 0 : (step >= 0.1 ? 1 : 2);
   lots = NormalizeDouble(lots, ld);
   ResetLastError();
   if(AccountFreeMarginCheck(s, dir == 1 ? OP_BUY : OP_SELL, lots) <= 0 || GetLastError() == 134)
     { Avisar("ORO-EA " + g_id[k] + ": margen insuficiente para " + DoubleToString(lots, 2) + " lotes."); return; }
   for(int i = 0; i < 3; i++)
     {
      price = (dir == 1) ? MarketInfo(s, MODE_ASK) : MarketInfo(s, MODE_BID);
      int tk = OrderSend(s, dir == 1 ? OP_BUY : OP_SELL, lots, NormalizeDouble(price, dg), Deslizamiento, sl, tp,
                         "ORO-EA " + g_id[k], g_magic[k], 0, dir == 1 ? clrGreen : clrRed);
      if(tk > 0)
        {
         g_tk[k] = tk;
         Avisar("ORO-EA ABIERTA " + g_id[k] + " " + (dir == 1 ? "COMPRA " : "VENTA ") + DoubleToString(lots, 2) + " lotes " + s + " @" + DoubleToString(price, dg) +
                " SL " + DoubleToString(sl, dg) + " TP " + DoubleToString(tp, dg) + " (riesgo " + DoubleToString(RiesgoPct, 2) + "%)");
         return;
        }
      Print("OrderSend ", g_id[k], " error ", GetLastError(), " (intento ", i + 1, ")");
      Sleep(1000);
     }
   Avisar("ORO-EA " + g_id[k] + ": NO se pudo abrir la orden. Revisa el registro de Expertos.");
  }

//--- Avisa del cierre de posiciones por stop/objetivo
void RevisarCierres()
  {
   for(int k = 0; k < NE; k++)
     {
      if(g_tk[k] <= 0) continue;
      if(BuscarOrden(k) >= 0) continue;
      if(OrderSelect(g_tk[k], SELECT_BY_TICKET) && OrderCloseTime() > 0)
        {
         double res = OrderProfit() + OrderSwap() + OrderCommission();
         string mot = (MathAbs(OrderClosePrice() - OrderTakeProfit()) < MarketInfo(OrderSymbol(), MODE_POINT) * 5) ? "OBJETIVO"
                    : (MathAbs(OrderClosePrice() - OrderStopLoss()) < MarketInfo(OrderSymbol(), MODE_POINT) * 5) ? "STOP" : "cierre";
         if(!IsTesting())
            Avisar("ORO-EA SALIDA " + g_id[k] + " (" + mot + ") " + OrderSymbol() + " @" + DoubleToString(OrderClosePrice(), (int)MarketInfo(OrderSymbol(), MODE_DIGITS)) +
                   " | Resultado " + DoubleToString(res, 2) + " " + AccountCurrency());
        }
      g_tk[k] = -1;
     }
  }

//+------------------------------------------------------------------+
//| Freno por caida del equity                                       |
//+------------------------------------------------------------------+
void ActualizarPico()
  {
   if(FrenoCaidaPct <= 0) { g_freno = false; return; }
   double eq = AccountEquity(), pico = eq;
   if(!IsTesting())
     {
      pico = GlobalVariableCheck(GV("PICO")) ? GlobalVariableGet(GV("PICO")) : eq;
      if(eq > pico) pico = eq;
      GlobalVariableSet(GV("PICO"), pico);
     }
   else
     {
      static double pt = 0;
      if(eq > pt) pt = eq;
      pico = pt;
     }
   g_freno = (eq <= pico * (1.0 - FrenoCaidaPct / 100.0));
   if(g_freno && !g_frenoAvisado)
     {
      g_frenoAvisado = true;
      Avisar("ORO-EA FRENO ACTIVADO: el equity (" + DoubleToString(eq, 2) + ") cayo " + DoubleToString(FrenoCaidaPct, 1) + "% desde su maximo (" + DoubleToString(pico, 2) +
             "). No se abriran operaciones nuevas. Para reanudar: ReiniciarPico=true.");
     }
   if(!g_freno) g_frenoAvisado = false;
  }

void Avisar(string m)
  {
   Print(m);
   if(NotificarPush && !IsTesting())
     {
      ResetLastError();
      if(!SendNotification(StringSubstr(m, 0, 250))) Print("SendNotification FALLO, error ", GetLastError(), " (4250-4253: revisa Herramientas > Opciones > Notificaciones y el MetaQuotes ID)");
     }
  }

void Panel()
  {
   if(IsTesting() && !IsVisualMode()) return;
   string t = "OroDolar_EA  |  riesgo " + DoubleToString(RiesgoPct, 2) + "%" + (SoloAlertas ? "  |  SOLO ALERTAS" : "") + "\n";
   double ch = 0; bool ok = RyCambio(ch);
   t += "Rend. real 20 ses.: " + (ok ? DoubleToString(ch, 2) : "SIN DATOS (D y S inactivas)") + "\n";
   t += "Freno: " + (g_freno ? "ACTIVADO" : "no") + "\n";
   for(int k = 0; k < NE; k++)
      t += g_id[k] + " " + g_sym[k] + (g_act[k] ? "" : " (desactivada)") + ": " + (BuscarOrden(k) >= 0 ? "ABIERTA" : "fuera") + "\n";
   Comment(t);
  }
//+------------------------------------------------------------------+
