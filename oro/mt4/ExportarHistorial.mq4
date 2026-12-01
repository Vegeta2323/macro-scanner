//+------------------------------------------------------------------+
//| ExportarHistorial.mq4  (script)                                  |
//| Exporta velas OHLC de varios simbolos y periodos a CSV en la     |
//| carpeta Common\Files, para validar las estrategias intradia      |
//| (proyecto macro-scanner, oro/informe_intradia_fx.md).            |
//| Uso: arrastrar sobre cualquier grafico. No opera ni cambia nada. |
//+------------------------------------------------------------------+
#property copyright "macro-scanner (oro/)"
#property version   "1.00"
#property strict
#property script_show_inputs

input string Simbolos  = "EURUSD,USDJPY";   // Simbolos separados por comas
input string Periodos  = "60,15";           // Periodos en minutos (60 = H1, 15 = M15)
input datetime Desde   = D'2019.01.01';     // Exportar desde esta fecha (hora del servidor)
input int    MaxBarras = 500000;            // Maximo de velas por archivo

void OnStart()
  {
   string sims[], pers[];
   int ns = StringSplit(Simbolos, ',', sims);
   int np = StringSplit(Periodos, ',', pers);
   int desfase = (int)(TimeCurrent() - TimeGMT());
   string resumen = "";
   for(int a = 0; a < ns; a++)
     {
      string s = sims[a];
      StringTrimLeft(s); StringTrimRight(s);
      if(!SymbolSelect(s, true)) { Print("No existe el simbolo ", s); continue; }
      int dg = (int)MarketInfo(s, MODE_DIGITS);
      for(int b = 0; b < np; b++)
        {
         int tf = (int)StringToInteger(pers[b]);
         int n = iBars(s, tf);
         if(n <= 1) { Print("Sin historial de ", s, " en ", tf, " min (abre su grafico y vuelve a ejecutar)"); continue; }
         iTime(s, tf, 1); Sleep(300);            // fuerza a MT4 a construir esta temporalidad
         n = iBars(s, tf);
         int lim = iBarShift(s, tf, Desde, false);
         if(lim < 1 || lim > n - 1) lim = n - 1;
         lim = MathMin(lim, MaxBarras);
         string fn = s + "_" + IntegerToString(tf) + ".csv";
         int h = FileOpen(fn, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_COMMON, ',');
         if(h == INVALID_HANDLE) { Print("No se pudo crear ", fn, " error ", GetLastError()); continue; }
         FileWrite(h, "time_server", "open", "high", "low", "close", "tick_volume");
         for(int i = lim; i >= 1; i--)     // la vela 0 (en curso) no se exporta
            FileWrite(h, TimeToString(iTime(s, tf, i), TIME_DATE | TIME_MINUTES),
                      DoubleToString(iOpen(s, tf, i), dg), DoubleToString(iHigh(s, tf, i), dg),
                      DoubleToString(iLow(s, tf, i), dg), DoubleToString(iClose(s, tf, i), dg),
                      IntegerToString(iVolume(s, tf, i)));
         FileClose(h);
         string linea = fn + ": " + IntegerToString(lim) + " velas, de " + TimeToString(iTime(s, tf, lim), TIME_DATE) +
                        " a " + TimeToString(iTime(s, tf, 1), TIME_DATE);
         Print(linea, " | hora del servidor = UTC", (desfase >= 0 ? "+" : ""), desfase / 3600);
         resumen += linea + "\n";
        }
     }
   Alert("Exportacion terminada (carpeta Common\\Files):\n", resumen);
  }
//+------------------------------------------------------------------+
