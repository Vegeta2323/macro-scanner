//+------------------------------------------------------------------+
//| FXIntra_EA.mq4                                                   |
//| Proyecto macro-scanner (oro/). Robot INTRADIA de EXPERIMENTO,    |
//| separado de OroDolarEA, para comparar resultados en demo.        |
//| Velas de 1 hora de USDJPY y EURUSD. Senal con la vela cerrada,   |
//| orden de mercado a la apertura de la hora siguiente.             |
//| NO es una recomendacion. Con 22 anos de datos la ventaja es      |
//| pequena (ver oro/informe_intradia_fx.md). Solo demo.             |
//|                                                                  |
//|  JO  compra USDJPY : cierre rompe el maximo de la vela de las    |
//|      07:00 UTC (08-11 UTC). Stop 2 ATR, objetivo 4R, 24 velas    |
//|  JD  compra USDJPY : cierre rompe el maximo de 20 velas.         |
//|      Stop 2 ATR, objetivo 4R, 24 velas                           |
//|  JM  compra USDJPY : cierre rompe el maximo de 55 velas, 07-16   |
//|      UTC. Stop 2 ATR, objetivo 4R, 48 velas                      |
//| v1.10 (2-12-2026): una sola compra de USDJPY a la vez (prioridad |
//|      JM > JO > JD) y stop de 2 ATR, segun 22 anos de datos.      |
//|  EO  VENTA  EURUSD : cierre rompe el minimo de la vela de las    |
//|      07:00 UTC (08-11 UTC). Stop 2 ATR, objetivo 4R, 24 velas    |
//| No se cierra al final del dia (modo "libre" del backtest).       |
//| Se adjunta a UN grafico (p. ej. USDJPY H1) y opera los 2 pares.  |
//+------------------------------------------------------------------+
#property copyright "macro-scanner (oro/)"
#property version   "1.10"
#property strict

input double RiesgoPct       = 0.25;    // Riesgo por operacion (% del equity)
input bool   UnaCompraUSDJPY = true;    // Solo una compra de USDJPY abierta a la vez entre JO, JD y JM (prioridad JM > JO > JD)
input double StopATRUSDJPY   = 2.0;     // Stop de JO, JD y JM en multiplos de ATR(14) de 1 hora
input double TopeCompraUSDJPY = 0.0;    // No comprar USDJPY por encima de este precio (0 = sin tope; p. ej. zona de intervencion)
input bool   ActJO           = true;    // Activar JO (compra USDJPY, ruptura apertura de Londres)
input bool   ActJD           = true;    // Activar JD (compra USDJPY, maximo de 20 velas)
input bool   ActJM           = true;    // Activar JM (compra USDJPY, maximo de 55 velas, 07-16 UTC)
input bool   ActEO           = true;    // Activar EO (VENTA EURUSD, ruptura apertura de Londres)
input double FrenoCaidaPct   = 10.0;    // Freno: no abrir nuevas si el equity cae X% desde su maximo (0 = sin freno)
input bool   ReiniciarPico   = false;   // Poner el maximo de referencia = equity actual (luego volver a false)
input bool   SoloAlertas     = false;   // true = solo avisa, no abre ordenes
input bool   NotificarPush   = true;    // Notificacion push a la app de MT4
input bool   LatidoDiario    = true;    // Un push al dia "sigo vivo" (a las 00:00 del servidor)
input bool   AvisarAlIniciar = true;    // Un push cada vez que el robot arranca
input bool   UsarLoteMinimo  = false;   // true = si el lote calculado es menor al minimo, usar el minimo
input int    VentanaMin      = 20;      // Solo abrir si la vela horaria lleva menos de X minutos
input int    Deslizamiento   = 30;      // Deslizamiento maximo (puntos)
input int    MagicBase       = 271201;  // Numero magico base (cada estrategia suma 1..4)
input int    DesfaseInvierno = 2;       // Hora del servidor menos UTC en invierno (LiteFinance = 2; en verano suma 1)
input string SimboloUSDJPY   = "";      // Nombre completo de USDJPY (vacio = automatico)
input string SimboloEURUSD   = "";      // Nombre completo de EURUSD (vacio = automatico)
input string Sufijo          = "";      // Sufijo manual (vacio = el del grafico)

#define NE 4
string   g_id[NE]   = {"JO", "JD", "JM", "EO"};
int      g_dir[NE]  = {1, 1, 1, -1};
double   g_k[NE]    = {1.5, 1.5, 1.5, 2.0};
double   g_r[NE]    = {4.0, 4.0, 4.0, 4.0};
int      g_bars[NE] = {24, 24, 48, 24};
string   g_sym[NE];
bool     g_act[NE];
int      g_magic[NE];
int      g_tk[NE];
datetime g_lastBar = 0;
bool     g_freno = false;
bool     g_frenoAvisado = false;

//+------------------------------------------------------------------+
string SufijoGrafico()
  {
   if(Sufijo != "") return Sufijo;
   string cs = Symbol();
   if(StringLen(cs) > 6) return StringSubstr(cs, 6);
   return "";
  }
string GV(string n) { return "FXI_EA_" + IntegerToString(AccountNumber()) + "_" + n; }

//--- Hora del servidor -> UTC (servidor EET/EEST: UTC+2 en invierno, +3 en verano con el horario europeo)
datetime LastSunday(int y, int m)
  {
   for(int d = 31; d >= 25; d--)
     {
      datetime t = StringToTime(StringFormat("%d.%02d.%02d 01:00", y, m, d));
      if(TimeMonth(t) == m && TimeDayOfWeek(t) == 0) return t;
     }
   return 0;
  }
int OffsetServidor(datetime ts)
  {
   int y = TimeYear(ts);
   datetime a = LastSunday(y, 3), b = LastSunday(y, 10);
   datetime utcw = ts - DesfaseInvierno * 3600;
   if(utcw >= a && utcw < b) return DesfaseInvierno + 1;
   return DesfaseInvierno;
  }
datetime ToUTC(datetime ts) { return ts - OffsetServidor(ts) * 3600; }
int HoraUTC(string s, int sh) { return TimeHour(ToUTC(iTime(s, PERIOD_H1, sh))); }

//+------------------------------------------------------------------+
int OnInit()
  {
   string suf = SufijoGrafico();
   string jpy = (SimboloUSDJPY != "" ? SimboloUSDJPY : "USDJPY" + suf);
   string eur = (SimboloEURUSD != "" ? SimboloEURUSD : "EURUSD" + suf);
   g_sym[0] = g_sym[1] = g_sym[2] = jpy; g_sym[3] = eur;
   g_act[0] = ActJO; g_act[1] = ActJD; g_act[2] = ActJM; g_act[3] = ActEO;
   g_k[0] = g_k[1] = g_k[2] = StopATRUSDJPY;
   for(int k = 0; k < NE; k++)
     {
      g_magic[k] = MagicBase * 10 + k + 1;
      if(!SymbolSelect(g_sym[k], true)) Print("AVISO: no se encuentra el simbolo ", g_sym[k], " (estrategia ", g_id[k], ")");
     }
   if(!IsTesting())
     {
      if(ReiniciarPico) GlobalVariableSet(GV("PICO"), AccountEquity());
      if(GlobalVariableCheck(GV("BAR"))) g_lastBar = (datetime)GlobalVariableGet(GV("BAR"));
      else g_lastBar = iTime(Symbol(), PERIOD_H1, 0);
      EventSetTimer(60);
     }
   for(int k2 = 0; k2 < NE; k2++) g_tk[k2] = BuscarOrden(k2);
   Panel();
   if(AvisarAlIniciar && !IsTesting())
      Avisar("FXI iniciado. Cuenta " + IntegerToString(AccountNumber()) + ", riesgo " + DoubleToString(RiesgoPct, 2) + "%. Analiza cada hora, al abrir la vela H1.");
   Print("FXIntra_EA iniciado. Cuenta ", AccountNumber(), " | Riesgo ", DoubleToString(RiesgoPct, 2), "% | Freno ", DoubleToString(FrenoCaidaPct, 1),
         "% | SoloAlertas=", SoloAlertas, " | desfase servidor-UTC ahora = ", OffsetServidor(TimeCurrent()), " h");
   return INIT_SUCCEEDED;
  }
void OnDeinit(const int reason) { EventKillTimer(); Comment(""); }

void OnTick()
  {
   datetime t0 = iTime(Symbol(), PERIOD_H1, 0);
   if(t0 == 0 || t0 == g_lastBar) return;
   g_lastBar = t0;
   if(!IsTesting()) GlobalVariableSet(GV("BAR"), (double)t0);
   NuevaVela(t0);
  }
void OnTimer() { RevisarCierres(); }

//+------------------------------------------------------------------+
void NuevaVela(datetime t0)
  {
   ActualizarPico();
   RevisarCierres();
   bool ventana = (TimeCurrent() - t0 <= VentanaMin * 60) || IsTesting();
   int orden[NE] = {2, 0, 1, 3};          // prioridad JM > JO > JD (como en el backtest); EO es independiente
   for(int z = 0; z < NE; z++)
     {
      int k = orden[z];
      if(!g_act[k]) continue;
      string s = g_sym[k];
      if(IsTesting() && s != Symbol()) continue;
      if(iBars(s, PERIOD_H1) < 400 || iClose(s, PERIOD_H1, 1) <= 0) { Print("Sin historial H1 suficiente para ", s); continue; }
      int tk = BuscarOrden(k);
      if(tk >= 0)
        {
         if(!SalidaPorTiempo(k, tk)) continue;
         g_tk[k] = -1;
        }
      if(g_freno || !ventana) continue;
      if(UnaCompraUSDJPY && k <= 2 && OtraCompraAbierta(k)) continue;
      string why = "";
      if(Senal(k, why))
        {
         Avisar("FXI SENAL " + g_id[k] + " " + (g_dir[k] == 1 ? "COMPRA " : "VENTA ") + s + ": " + why);
         if(!SoloAlertas)
           {
            if(k <= 2 && TopeCompraUSDJPY > 0 && MarketInfo(s, MODE_ASK) >= TopeCompraUSDJPY)
               Avisar("FXI " + g_id[k] + ": precio por encima del tope de compra (" + DoubleToString(TopeCompraUSDJPY, 3) + "), no se abre.");
            else Abrir(k);
           }
        }
     }
   if(LatidoDiario && !IsTesting() && TimeHour(t0) == 0)
     {
      int ab = 0;
      for(int q = 0; q < NE; q++) if(BuscarOrden(q) >= 0) ab++;
      Avisar("FXI OK " + TimeToString(t0, TIME_DATE) + ": " + IntegerToString(ab) + " posiciones abiertas" + (g_freno ? ", FRENO ACTIVADO" : "") + ", equity " + DoubleToString(AccountEquity(), 2));
     }
   Panel();
  }

//+------------------------------------------------------------------+
double Cl(string s, int sh) { return iClose(s, PERIOD_H1, sh); }
double MaxHigh(string s, int desde, int n)
  {
   double m = -1;
   for(int i = desde; i < desde + n; i++) { double h = iHigh(s, PERIOD_H1, i); if(h > m) m = h; }
   return m;
  }
//--- Rango de la vela de las 07:00 UTC del mismo dia, valido si la vela de senal esta entre las 08 y las 11 UTC
bool RangoLondres(string s, double &orh, double &orl)
  {
   datetime tu = ToUTC(iTime(s, PERIOD_H1, 1));
   int h = TimeHour(tu);
   if(h < 8 || h > 11) return false;
   int j = 1 + (h - 7);
   datetime tj = ToUTC(iTime(s, PERIOD_H1, j));
   if(TimeHour(tj) != 7 || TimeDay(tj) != TimeDay(tu)) return false;
   orh = iHigh(s, PERIOD_H1, j); orl = iLow(s, PERIOD_H1, j);
   return true;
  }

bool Senal(int k, string &why)
  {
   string s = g_sym[k];
   int dg = (int)MarketInfo(s, MODE_DIGITS);
   double c = Cl(s, 1), c2 = Cl(s, 2), orh = 0, orl = 0;
   switch(k)
     {
      case 0:   // JO
        if(RangoLondres(s, orh, orl) && c > orh && c2 <= orh)
          { why = "cierre " + DoubleToString(c, dg) + " rompe el maximo de las 07 UTC (" + DoubleToString(orh, dg) + ")"; return true; }
        return false;
      case 1:   // JD
        {
         double m = MaxHigh(s, 2, 20);
         if(c > m) { why = "cierre " + DoubleToString(c, dg) + " rompe el maximo de 20 velas (" + DoubleToString(m, dg) + ")"; return true; }
         return false;
        }
      case 2:   // JM
        {
         int h = HoraUTC(s, 1);
         double m = MaxHigh(s, 2, 55);
         if(h >= 7 && h <= 16 && c > m) { why = "cierre " + DoubleToString(c, dg) + " rompe el maximo de 55 velas (" + DoubleToString(m, dg) + ") a las " + IntegerToString(h) + " UTC"; return true; }
         return false;
        }
      case 3:   // EO
        if(RangoLondres(s, orh, orl) && c < orl && c2 >= orl)
          { why = "cierre " + DoubleToString(c, dg) + " rompe el minimo de las 07 UTC (" + DoubleToString(orl, dg) + ")"; return true; }
        return false;
     }
   return false;
  }

//+------------------------------------------------------------------+
bool OtraCompraAbierta(int k)
  {
   for(int q = 0; q <= 2; q++) if(q != k && BuscarOrden(q) >= 0) return true;
   return false;
  }

int BuscarOrden(int k)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      if(!OrderSelect(i, SELECT_BY_POS, MODE_TRADES)) continue;
      if(OrderMagicNumber() == g_magic[k] && OrderSymbol() == g_sym[k] && OrderCloseTime() == 0) return OrderTicket();
     }
   return -1;
  }

bool SalidaPorTiempo(int k, int tk)
  {
   if(!OrderSelect(tk, SELECT_BY_TICKET)) return false;
   int sh = iBarShift(g_sym[k], PERIOD_H1, OrderOpenTime());
   if(sh < g_bars[k] + 1) return false;
   if(SoloAlertas) return false;
   double px = (OrderType() == OP_BUY) ? MarketInfo(g_sym[k], MODE_BID) : MarketInfo(g_sym[k], MODE_ASK);
   for(int i = 0; i < 3; i++)
     {
      if(OrderClose(tk, OrderLots(), px, Deslizamiento, clrOrange))
        { Avisar("FXI SALIDA " + g_id[k] + " por tiempo (" + IntegerToString(g_bars[k]) + " velas) en " + g_sym[k]); return true; }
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
   double c = Cl(s, 1), a = iATR(s, PERIOD_H1, 14, 1);
   double dist = g_k[k] * a;
   if(dist <= 0) return;
   double sl = NormalizeDouble(c - dir * dist, dg);
   double tp = NormalizeDouble(c + dir * g_r[k] * dist, dg);
   double price = (dir == 1) ? MarketInfo(s, MODE_ASK) : MarketInfo(s, MODE_BID);
   if((price - sl) * dir <= 0 || (tp - price) * dir <= 0) { Avisar("FXI " + g_id[k] + ": el precio ya paso el stop o el objetivo, no se abre."); return; }
   double stopLvl = MarketInfo(s, MODE_STOPLEVEL) * MarketInfo(s, MODE_POINT);
   if(MathAbs(price - sl) <= stopLvl || MathAbs(tp - price) <= stopLvl) { Avisar("FXI " + g_id[k] + ": stop o tp demasiado cerca (nivel minimo del broker)."); return; }
   double tv = MarketInfo(s, MODE_TICKVALUE), ts = MarketInfo(s, MODE_TICKSIZE);
   if(tv <= 0 || ts <= 0) { Avisar("FXI " + g_id[k] + ": no se pudo calcular el valor del tick."); return; }
   double riesgoLote = dist / ts * tv;
   double lots = AccountEquity() * RiesgoPct / 100.0 / riesgoLote;
   double step = MarketInfo(s, MODE_LOTSTEP), mn = MarketInfo(s, MODE_MINLOT), mx = MarketInfo(s, MODE_MAXLOT);
   lots = MathFloor(lots / step + 1e-9) * step;
   if(lots < mn)
     {
      if(!UsarLoteMinimo) { Avisar("FXI " + g_id[k] + ": con " + DoubleToString(RiesgoPct, 2) + "% el lote calculado es menor al minimo (" + DoubleToString(mn, 2) + "). No se abre."); return; }
      lots = mn;
     }
   if(lots > mx) lots = mx;
   int ld = (step >= 1.0) ? 0 : (step >= 0.1 ? 1 : 2);
   lots = NormalizeDouble(lots, ld);
   ResetLastError();
   if(AccountFreeMarginCheck(s, dir == 1 ? OP_BUY : OP_SELL, lots) <= 0 || GetLastError() == 134)
     { Avisar("FXI " + g_id[k] + ": margen insuficiente para " + DoubleToString(lots, 2) + " lotes."); return; }
   for(int i = 0; i < 3; i++)
     {
      price = (dir == 1) ? MarketInfo(s, MODE_ASK) : MarketInfo(s, MODE_BID);
      int tk = OrderSend(s, dir == 1 ? OP_BUY : OP_SELL, lots, NormalizeDouble(price, dg), Deslizamiento, sl, tp,
                         "FXI " + g_id[k], g_magic[k], 0, dir == 1 ? clrGreen : clrRed);
      if(tk > 0)
        {
         g_tk[k] = tk;
         Avisar("FXI ABIERTA " + g_id[k] + " " + (dir == 1 ? "COMPRA " : "VENTA ") + DoubleToString(lots, 2) + " lotes " + s + " @" + DoubleToString(price, dg) +
                " SL " + DoubleToString(sl, dg) + " TP " + DoubleToString(tp, dg) + " (riesgo " + DoubleToString(RiesgoPct, 2) + "%)");
         return;
        }
      Print("OrderSend ", g_id[k], " error ", GetLastError(), " (intento ", i + 1, ")");
      Sleep(1000);
     }
   Avisar("FXI " + g_id[k] + ": NO se pudo abrir la orden. Revisa el registro de Expertos.");
  }

void RevisarCierres()
  {
   for(int k = 0; k < NE; k++)
     {
      if(g_tk[k] <= 0) continue;
      if(BuscarOrden(k) >= 0) continue;
      if(OrderSelect(g_tk[k], SELECT_BY_TICKET) && OrderCloseTime() > 0)
        {
         double res = OrderProfit() + OrderSwap() + OrderCommission();
         double pt = MarketInfo(OrderSymbol(), MODE_POINT) * 5;
         string mot = (MathAbs(OrderClosePrice() - OrderTakeProfit()) < pt) ? "OBJETIVO" : (MathAbs(OrderClosePrice() - OrderStopLoss()) < pt) ? "STOP" : "cierre";
         if(!IsTesting())
            Avisar("FXI SALIDA " + g_id[k] + " (" + mot + ") " + OrderSymbol() + " @" + DoubleToString(OrderClosePrice(), (int)MarketInfo(OrderSymbol(), MODE_DIGITS)) +
                   " | Resultado " + DoubleToString(res, 2) + " " + AccountCurrency());
        }
      g_tk[k] = -1;
     }
  }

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
   else { static double pt = 0; if(eq > pt) pt = eq; pico = pt; }
   g_freno = (eq <= pico * (1.0 - FrenoCaidaPct / 100.0));
   if(g_freno && !g_frenoAvisado)
     {
      g_frenoAvisado = true;
      Avisar("FXI FRENO ACTIVADO: el equity (" + DoubleToString(eq, 2) + ") cayo " + DoubleToString(FrenoCaidaPct, 1) + "% desde su maximo (" + DoubleToString(pico, 2) +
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
   string t = "FXIntra_EA (experimento) | riesgo " + DoubleToString(RiesgoPct, 2) + "%" + (SoloAlertas ? " | SOLO ALERTAS" : "") + "\n";
   t += "Hora servidor-UTC: +" + IntegerToString(OffsetServidor(TimeCurrent())) + " h | Freno: " + (g_freno ? "ACTIVADO" : "no") + "\n";
   for(int k = 0; k < NE; k++)
      t += g_id[k] + " " + (g_dir[k] == 1 ? "compra " : "venta ") + g_sym[k] + (g_act[k] ? "" : " (desactivada)") + ": " + (BuscarOrden(k) >= 0 ? "ABIERTA" : "fuera") + "\n";
   Comment(t);
  }
//+------------------------------------------------------------------+
